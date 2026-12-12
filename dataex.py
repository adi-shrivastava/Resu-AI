
import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.linear_model import LogisticRegression
model = LogisticRegression()
Vectorizer=TfidfVectorizer()

reader=PdfReader("resume.pdf")
text=""
for page in reader.pages:
    text+=page.extract_text()

resume_text=text.lower()

skillset = [
    "python", "flask", "sql", "docker",
    "java", "spring boot", "mongodb",
    "react", "html", "css", "django",
    "fastapi", "postgresql"
]
education_keywords = [
    "b.tech",
    "btech",
    "bachelor of technology",
    "b.e.",
    "bachelor of engineering",
    "b.sc",
    "bachelor of science",
    "m.tech",
    "mtech",
    "master of technology",
    "m.sc",
    "master of science",
    "mba",
    "phd",
    "bca",
    "mca"
]
institution_keywords = [
    "indian institute of technology madras",
    "iit bombay",
    "iit delhi",
    "iit kanpur",
    "iit roorkee",
    "iit indore",
    "nit trichy",
    "nit warangal",
    "bits pilani",
    "indore institute of science and technology",
    "university of delhi",
    "mumbai university",
    "anna university"
]

role_keywords = [
    "software developer",
    "backend developer",
    "frontend developer",
    "full stack developer",
    "data analyst",
    "data scientist",
    "machine learning engineer",
    "python developer",
    "web developer",
    "devops engineer"
]

status_keywords = {
    "completed": ["graduated", "completed", "degree awarded"],
    "pursuing": ["pursuing", "currently studying", "enrolled"],
    "expected": ["expected", "anticipated", "expected graduation"]
}

experience_types = {
    "internship": ["intern", "internship", "trainee"],
    "full_time": ["full-time", "full time", "permanent"],
    "part_time": ["part-time", "part time"],
    "project": ["academic project", "personal project", "project"]
}

def extract_candidate_profile(resume_text):

    text = resume_text.lower()

    # 1. Extract skills
    skills = [
        skill for skill in skillset
        if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", text)
    ]

    # 2. Extract degrees
    degrees = [
        degree for degree in education_keywords
        if re.search(r"(?<!\w)" + re.escape(degree) + r"(?!\w)", text)
    ]

    # 3. Extract institutions
    institutions = [
        institution for institution in institution_keywords
        if institution in text
    ]

    # 4. Extract qualification status
    status = []

    for category, keywords in status_keywords.items():
        if any(keyword in text for keyword in keywords):
            status.append(category)

    # 5. Extract job roles
    role_keywords = [
        "software developer", "backend developer",
        "frontend developer", "full stack developer",
        "data analyst", "data scientist",
        "machine learning engineer", "python developer",
        "devops engineer"
    ]

    roles = [
        role for role in role_keywords
        if role in text
    ]

    # 6. Extract experience duration
    durations = re.findall(
        r"\b\d+(?:\.\d+)?\s*(?:years?|yrs?|months?|mos?)\b",
        text
    )

    total_months = 0

    for duration in durations:
        number = float(re.search(r"\d+(?:\.\d+)?", duration).group())

        if "year" in duration or "yr" in duration:
            total_months += number * 12
        else:
            total_months += number

    return {
        "skills": skills,
        "degrees": degrees,
        "institutions": institutions,
        "status": status,
        "roles": roles,
        "experience_months": total_months
    }



job_requirements = {
    "skills": ["python", "flask", "sql"],
    "degree": ["bachelor of technology"],
    "experience_months": 6
}
job_description="""Python Developer with 1.5 years of experience."""
def calculate_candidate_score(resume_text, job_description, job_requirements):

    # 1. Extract candidate profile
    profile = extract_candidate_profile(resume_text)
    # 2. ML score
    pair = [resume_text + " " + job_description]
    vector = Vectorizer.transform(pair)
    ml_score = model.predict_proba(vector)[0][1] * 100

    # 3. Skill score
    required_skills = job_requirements["skills"]

    matched_skills = [
        skill for skill in required_skills
        if skill in profile["skills"]
    ]

    skill_score = (
        len(matched_skills) / len(required_skills) * 100
        if required_skills else 100
    )

    # 4. Education score
    required_degrees = job_requirements["degree"]

    education_score = (
        100 if any(
            degree in profile["degrees"]
            for degree in required_degrees
        ) else 0
    ) if profile["degrees"] else None

    # 5. Experience score
    required_months = job_requirements["experience_months"]
    candidate_months = profile["experience_months"]

    experience_score = (
        min(candidate_months / required_months * 100, 100)
        if required_months > 0 and candidate_months > 0
        else None
    )

    # 6. Weighted final score
    components = [
        (ml_score, 0.30),
        (skill_score, 0.40),
        (education_score, 0.15),
        (experience_score, 0.15)
    ]

    available = [
        (score, weight)
        for score, weight in components
        if score is not None
    ]


    final_score = sum(
        score * weight for score, weight in available
    ) / sum(weight for score, weight in available)

    return {
        "ml_score": round(ml_score, 2),
        "skill_score": round(skill_score, 2),
        "education_score": education_score,
        "experience_score": experience_score,
        "final_score": round(final_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": [
            skill for skill in required_skills
            if skill not in matched_skills
        ],
        "profile": profile
    }
print(calculate_candidate_score(resume_text, job_description, job_requirements))
print(extract_candidate_profile(resume_text))