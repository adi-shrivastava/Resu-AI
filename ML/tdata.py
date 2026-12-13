import pandas as pd

data = {
    "resume_text": [
        "Python Flask SQL backend developer",
        "Java Spring Boot MongoDB developer",
        "Python Django REST API developer",
        "React HTML CSS frontend developer",
        "Python Pandas NumPy data analyst",
        "C++ algorithms data structures",
        "Python TensorFlow machine learning",
        "Node.js Express MongoDB backend",
        "JavaScript React frontend developer",
        "Python SQL Docker backend developer",
        "Java Spring Hibernate developer",
        "Python FastAPI PostgreSQL developer",
        "AWS Docker Kubernetes DevOps",
        "Python scikit-learn data science",
        "HTML CSS JavaScript web developer",
        "Python Flask REST API SQL",
        "C++ Java data structures algorithms",
        "Python Excel SQL data analyst",
        "React Node.js JavaScript full stack",
        "Python PyTorch deep learning"
    ],

    "job_description": [
        "Python Flask backend developer with SQL",
        "Python Django developer with REST API",
        "Java Spring Boot MongoDB developer",
        "React frontend developer HTML CSS",
        "Python data analyst with Pandas NumPy",
        "C++ developer with algorithms and data structures",
        "Machine learning engineer with Python TensorFlow",
        "Node.js Express backend developer MongoDB",
        "React JavaScript frontend developer",
        "Java Spring Hibernate backend developer",
        "Python FastAPI PostgreSQL backend developer",
        "DevOps engineer AWS Docker Kubernetes",
        "Data scientist Python scikit-learn",
        "Frontend web developer HTML CSS JavaScript",
        "Python Flask SQL backend engineer",
        "Java developer C++ algorithms",
        "Data analyst Python SQL Excel",
        "Full stack developer React Node.js",
        "Deep learning engineer Python PyTorch",
        "Python backend developer Docker SQL"
    ],

    "label": [
    1, 0, 0, 1, 1,
    1, 1, 1, 1, 0,
    0, 0, 0, 0, 0,
    0, 0, 0, 0, 0
]
}

df = pd.DataFrame(data)
df.to_csv("training_data.csv", index=False)

print(df.shape)
print(df["label"].value_counts())

print("Total examples:", len(df))
print("\nLabel distribution:")
print(df["label"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

from sklearn.model_selection import train_test_split
import pandas as pd
df=pd.read_csv("training_data.csv")
from sklearn.model_selection import train_test_split
import pandas as pd

df = pd.read_csv("training_data.csv")

X = df[["resume_text", "job_description"]]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training examples:", len(X_train))
print("Testing examples:", len(X_test))

from sklearn.feature_extraction.text import TfidfVectorizer

# Combine resume and JD
X_text = (
    X["resume_text"] + " " + X["job_description"]
)

# Split the combined text
X_train_text = (
    X_train["resume_text"] + " " + X_train["job_description"]
)

X_test_text = (
    X_test["resume_text"] + " " + X_test["job_description"]
)

# Learn vocabulary and IDF from training data only
vectorizer = TfidfVectorizer()

X_train_vectors = vectorizer.fit_transform(X_train_text)

# Transform test data using the same vocabulary
X_test_vectors = vectorizer.transform(X_test_text)

print("Training shape:", X_train_vectors.shape)
print("Testing shape:", X_test_vectors.shape)

from sklearn.linear_model import LogisticRegression

# Create model
model = LogisticRegression()

# Train model
model.fit(X_train_vectors, y_train)

print("Model training completed!")

#Testing on new record 
new_resume = "Python developer with Flask SQL and REST API experience"

new_jd = "Looking for a Python Flask backend developer"

new_pair = [new_resume + " " + new_jd]

# Convert using the existing TF-IDF vectorizer
new_vector = vectorizer.transform(new_pair)

# Predict
prediction = model.predict(new_vector)

print("Prediction:", prediction[0])

if prediction[0] == 1:
    print("Relevant Match")
else:
    print("Not Relevant")


from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# Predict on unseen test data
y_pred = model.predict(X_test_vectors)

print("Actual labels:", y_test.values)
print("Predicted labels:", y_pred)

print("Accuracy:", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred, zero_division=0))
print("Recall:", recall_score(y_test, y_pred, zero_division=0))
print("F1 Score:", f1_score(y_test, y_pred, zero_division=0))


import pandas as pd

job_description = "Python Flask SQL backend developer"

resumes = [
    "Python Flask SQL REST API developer",
    "Java Spring Boot MongoDB developer",
    "Python Django SQL backend developer",
    "React HTML CSS frontend developer",
    "Python FastAPI PostgreSQL backend developer Flask sql"
]

# Combine each resume with the same JD
pairs = [
    resume + " " + job_description
    for resume in resumes
]

# Convert text into TF-IDF vectors
resume_vectors = vectorizer.transform(pairs)

# Get probability of relevant class (1)
scores = model.predict_proba(resume_vectors)[:, 1]

# Create ranking table
results = pd.DataFrame({
    "resume": resumes,
    "match_score": scores * 100

})

results = results.sort_values(
    by="match_score",
    ascending=False
)

print(results.to_string(index=False))

from pypdf import PdfReader

reader = PdfReader("resume.pdf")
import re

text_base = """
Bachelor of Technology in Computer Science
Indore Institute of Science and Technology
2024 - 2028
Currently pursuing the degree.
Software Developer Intern
Worked at ABC Technologies for 6 months.
Personal Project: URL Shortener
"""
text=text_base.lower()

skillset = [
    "python", "flask", "sql", "docker",
    "java", "spring boot", "mongodb",
    "react", "html", "css", "django",
    "fastapi", "postgresql"
]
degreeset = [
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
    "iit madras",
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

experience_types = {
    "internship": ["intern", "internship", "trainee"],
    "full_time": ["full-time", "full time", "permanent"],
    "part_time": ["part-time", "part time"],
    "project": ["academic project", "personal project", "project"]
}

types_found = []

for exp_type, keywords in experience_types.items():
    for keyword in keywords:
        if re.search(
            r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
            text.lower()
        ):
            types_found.append(exp_type)
            break

print("Experience types:", types_found)

roles_found = []

for role in role_keywords:
    if re.search(
        r"(?<!\w)" + re.escape(role) + r"(?!\w)",
        text.lower()
    ):
        roles_found.append(role)

print("Roles found:", roles_found)

institutions_found = []

status_keywords = {
    "completed": ["graduated", "completed", "degree awarded"],
    "pursuing": ["pursuing", "currently studying", "enrolled"],
    "expected": ["expected", "anticipated", "expected graduation"]
}

qualification_status = []

experience_durations = re.findall(
    r"\b\d+(?:\.\d+)?\s*(?:years?|yrs?|months?|mos?)\b",
    text.lower()
)

total_months = 0

for duration in experience_durations:

    number = float(re.search(r"\d+(?:\.\d+)?", duration).group())

    if "year" in duration or "yr" in duration:
        total_months += number * 12

    elif "month" in duration or "mo" in duration:
        total_months += number

print("Total experience:", total_months, "months")

print("Experience durations:", experience_durations)

for status, keywords in status_keywords.items():
    for keyword in keywords:
        if re.search(
            r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
            text
        ):
            qualification_status.append(status)
            break

print("Qualification status:", qualification_status)
for institutions in institution_keywords:
    if re.search(r"(?<!\w)" + re.escape(institutions) + r"(?!\w)",text):
        institutions_found.append(institutions)
print("Institutions Found : ",institutions_found)
jd = "Python Flask SQL backend developer"

jd_skills = [
    skill for skill in skillset
    if re.search(
        r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
        jd.lower()
    )
]

degreematch=[]
for degree in degreeset:
    if re.search(r"(?<!\w)" + re.escape(degree) + r"(?!\w)",text):
        degreematch.append(degree)
print("Degrees Found : ",degreematch)

print("Required skills:", jd_skills)
coverage_scores=[]
for resume in resumes:
    resume_lower = resume.lower()

    matched = [
        skill for skill in jd_skills
        if re.search(
            r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
            resume_lower
        )
    ]

    missing = [
        skill for skill in jd_skills
        if skill not in matched
    ]

    coverage = len(matched) / len(jd_skills) * 100
    coverage_scores.append(coverage)
    print("\nResume:", resume)
    print("Matched:", matched)
    print("Missing:", missing)
    print(f"Skill coverage: {coverage:.2f}%")


#testing json posted 
job_requirements = {
    "job_title": "Python Backend Developer",
    "skills": ["python", "flask", "sql"],
    "degree": ["bachelor of technology"],
    "experience_months": 6
}
education_score = 100 if any(
    degree in job_requirements["degree"]
    for degree in degreematch
) else 0

required_months = job_requirements["experience_months"]

experience_score = min(
    (total_months / required_months) * 100,
    100
) if required_months > 0 else 100

ml_score = scores[0] * 100

skill_score = len(matched) / len(job_requirements["skills"]) * 100

final_score = (
    ml_score * 0.30 +
    skill_score * 0.40 +
    education_score * 0.15 +
    experience_score * 0.15
)

print("ML Score:", round(ml_score, 2))
print("Skill Score:", round(skill_score, 2))
print("Education Score:", education_score)
print("Experience Score:", experience_score)
print("Final Score:", round(final_score, 2))



print(results)

