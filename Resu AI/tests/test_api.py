from fastapi.testclient import TestClient
from uuid import uuid4

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_jinja_pages_render():
    assert "Match by meaning" in client.get("/").text
    assert "Log in" in client.get("/login").text
    assert "Create account" in client.get("/signup").text


def test_job_and_match_flow():
    job_response = client.post(
        "/jobs",
        data={"raw_text": "Python Flask SQL backend developer. Minimum 2 years experience."},
    )
    assert job_response.status_code == 200
    job_id = job_response.json()["job_id"]

    resume_response = client.post(
        "/resumes",
        files={
            "file": (
                "candidate.txt",
                b"Alex Candidate\nPython Flask SQL developer.\nWorked 3 years.\n",
                "text/plain",
            )
        },
    )
    assert resume_response.status_code == 200

    match_response = client.get(f"/match/{job_id}")
    assert match_response.status_code == 200
    payload = match_response.json()
    assert payload["candidates"]
    assert "composite_score" in payload["candidates"][0]


def test_signup_login_logout_flow():
    email = f"taylor-{uuid4().hex}@example.com"
    signup_response = client.post(
        "/auth/signup",
        data={
            "name": "Taylor Recruiter",
            "email": email,
            "password": "securepass123",
            "role": "recruiter",
        },
    )
    assert signup_response.status_code == 200
    assert signup_response.json()["user"]["role"] == "recruiter"

    me_response = client.get("/auth/me")
    assert me_response.status_code == 200

    logout_response = client.post("/auth/logout")
    assert logout_response.status_code == 200
    assert logout_response.json()["logged_out"] is True

    client.post("/auth/login", data={
        "email": email,
        "password": "wrong-password",
    })
    assert client.get("/auth/me").status_code == 401

    login_response = client.post("/auth/login", data={
        "email": email,
        "password": "securepass123",
    })
    assert login_response.status_code == 200

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Recruiter workspace" in dashboard.text
