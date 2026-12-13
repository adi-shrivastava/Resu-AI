import time
import hashlib
import secrets
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.db import Database
from app.parsers.resume_parser import parse_resume
from app.parsers.job_parser import parse_job
from app.services.embedding import EmbeddingService
from app.services.scoring import rank_candidates
from app.services.explainer import ExplanationService
from app.services.bias import run_bias_audit


app = FastAPI(
    title="ResuMatch AI",
    description="Semantic resume-to-job description matching and ranking",
    version="1.0.0",
)
app.mount(
    "/static",
    StaticFiles(directory=Path(__file__).parent / "static"),
    name="static",
)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

db = Database(settings.database_path)
embedder = EmbeddingService(settings.embedding_model)
explainer = ExplanationService()
metrics = {"requests": 0, "errors": 0, "latency_total_ms": 0.0}


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    return secrets.compare_digest(hash_password(password, salt).split("$", 1)[1], expected)


def current_user(request: Request):
    return db.get_session_user(request.cookies.get("resumatch_session"))


@app.middleware("http")
async def request_metrics(request: Request, call_next):
    start = time.perf_counter()
    metrics["requests"] += 1
    try:
        response = await call_next(request)
        if response.status_code >= 400:
            metrics["errors"] += 1
        return response
    except Exception:
        metrics["errors"] += 1
        raise
    finally:
        elapsed = (time.perf_counter() - start) * 1000
        metrics["latency_total_ms"] += elapsed


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status": exc.status_code, "path": str(request.url.path)},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"error": str(exc), "status": 400, "path": str(request.url.path)},
    )


def validate_upload(filename: str, content: bytes):
    extension = Path(filename).suffix.lower()
    if extension not in {".pdf", ".docx", ".txt"}:
        raise HTTPException(400, "Unsupported file format. Use PDF, DOCX, or TXT.")
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit.")


@app.get("/", include_in_schema=False)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": current_user(request)},
    )


@app.get("/login", include_in_schema=False)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={"user": current_user(request)},
    )


@app.get("/signup", include_in_schema=False)
async def signup_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/signup.html",
        context={"user": current_user(request)},
    )


@app.post("/auth/signup")
async def signup(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(default="candidate"),
):
    name = name.strip()
    email = email.strip().lower()
    role = role if role in {"candidate", "recruiter"} else "candidate"
    if len(name) < 2:
        raise HTTPException(400, "Name must contain at least 2 characters.")
    if "@" not in email or "." not in email:
        raise HTTPException(400, "Enter a valid email address.")
    if len(password) < 8:
        raise HTTPException(400, "Password must contain at least 8 characters.")
    if db.get_user_by_email(email):
        raise HTTPException(409, "An account with this email already exists.")

    user_id = db.create_user(name, email, hash_password(password), role)
    session_id = secrets.token_urlsafe(32)
    db.create_session(session_id, user_id)
    user = db.get_user_by_id(user_id)
    response = JSONResponse({"user": user})
    response.set_cookie(
        "resumatch_session",
        session_id,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )
    return response


@app.post("/auth/login")
async def login(
    email: str = Form(...),
    password: str = Form(...),
):
    user = db.get_user_by_email(email.strip())
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password.")

    session_id = secrets.token_urlsafe(32)
    db.create_session(session_id, int(user["id"]))
    public_user = db.get_user_by_id(int(user["id"]))
    response = JSONResponse({"user": public_user})
    response.set_cookie(
        "resumatch_session",
        session_id,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )
    return response


@app.post("/auth/logout")
async def logout(request: Request):
    db.delete_session(request.cookies.get("resumatch_session"))
    response = JSONResponse({"logged_out": True})
    response.delete_cookie("resumatch_session")
    return response


@app.get("/auth/me")
async def me(request: Request):
    user = current_user(request)
    if not user:
        raise HTTPException(401, "Please log in.")
    return {"user": user}


@app.get("/dashboard")
async def dashboard(request: Request):
    user = current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)

    if user["role"] == "recruiter":
        return templates.TemplateResponse(
            request=request,
            name="recruiter/r_dashboard.html",
            context={
                "user": user,
                "summary": db.dashboard_summary(),
            },
        )

    return templates.TemplateResponse(
        request=request,
        name="candidate/c_dashboard.html",
        context={"user": user},
    )


@app.get("/api/dashboard")
async def dashboard_data(request: Request):
    user = current_user(request)
    if not user:
        raise HTTPException(401, "Please log in.")
    return {"user": user, "summary": db.dashboard_summary()}


@app.get("/candidates")
async def candidates(request: Request):
    user = current_user(request)
    if not user:
        raise HTTPException(401, "Please log in.")
    return {"candidates": db.list_candidates()}


@app.get("/health")
async def health():
    return {
        "status": "ready",
        "database": "ready",
        "embedding_model": settings.embedding_model,
        "llm_configured": bool(settings.openai_api_key or settings.gemini_api_key),
    }


@app.get("/metrics")
async def get_metrics():
    requests = metrics["requests"]
    return {
        "request_count": requests,
        "error_count": metrics["errors"],
        "error_rate": round(metrics["errors"] / requests, 6) if requests else 0.0,
        "average_latency_ms": round(
            metrics["latency_total_ms"] / requests, 3
        ) if requests else 0.0,
    }


@app.post("/resumes")
async def upload_resume(file: UploadFile = File(...)):
    content = await file.read()
    validate_upload(file.filename or "", content)
    try:
        parsed = parse_resume(file.filename or "", content)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc

    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    source_ref = upload_dir / f"{int(time.time() * 1000)}_{file.filename}"
    source_ref.write_bytes(content)
    embedding = embedder.embed(parsed.raw_text)
    candidate_id = db.insert_candidate({
        "name": parsed.candidate_name,
        "raw_text": parsed.raw_text,
        "skills": parsed.skills,
        "experience_years": parsed.experience_years,
        "education": parsed.education.model_dump(),
        "source_file_ref": str(source_ref),
        "embedding": embedding,
    })
    return {
        "candidate_id": candidate_id,
        "candidate_name": parsed.candidate_name,
        "skills": parsed.skills,
        "experience_years": parsed.experience_years,
        "education": parsed.education.model_dump(),
    }


@app.post("/jobs")
async def create_job(
    raw_text: str = Form(default=""),
    file: UploadFile | None = File(default=None),
):
    content = b""
    filename = ""
    if file is not None:
        content = await file.read()
        filename = file.filename or ""
        validate_upload(filename, content)
    if not raw_text and not content:
        raise HTTPException(400, "Provide raw_text or a PDF/DOCX/TXT file.")
    try:
        parsed = parse_job(raw_text=raw_text, filename=filename, content=content)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc
    embedding = embedder.embed(parsed.raw_text)
    job_id = db.insert_job({
        "title": parsed.title,
        "raw_text": parsed.raw_text,
        "required_skills": parsed.required_skills,
        "preferred_skills": parsed.preferred_skills,
        "min_experience_years": parsed.min_experience_years,
        "required_education": parsed.required_education,
        "embedding": embedding,
    })
    return {
        "job_id": job_id,
        "title": parsed.title,
        "required_skills": parsed.required_skills,
        "preferred_skills": parsed.preferred_skills,
        "min_experience_years": parsed.min_experience_years,
        "required_education": parsed.required_education,
    }


@app.get("/match/{job_id}")
async def match_job(job_id: int):
    try:
        results = rank_candidates(db, job_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc

    for result in results:
        explanation, source = explainer.explain(
            result["candidate_name"], result
        )
        result["explanation"] = explanation
        result["explanation_source"] = source
        db.save_match_result({
            "job_id": job_id,
            **result,
        })
    return {
        "job_id": job_id,
        "embedding_model": settings.embedding_model,
        "weights": {
            "semantic": settings.semantic_weight,
            "skills": settings.skills_weight,
            "experience": settings.experience_weight,
            "education": settings.education_weight,
        },
        "candidates": results,
    }


@app.post("/audit/{job_id}")
async def audit_job(job_id: int):
    try:
        return run_bias_audit(db, job_id, embedder)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
