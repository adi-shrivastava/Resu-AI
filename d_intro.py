
import re
import numpy as np
from pypdf import PdfReader

reader = PdfReader("resume.pdf")

text = ""

for page in reader.pages:
    text += page.extract_text() or ""

text = text.lower()

# Common vocabulary
skillset = ["python", "sql", "docker","go","kubernetes","redis","java","c++","javascript","html","css","aws","azure","gcp","linux","git"]

# Extract resume skills as a binary vector
resume_vector = []

for skill in skillset:
    pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

    if re.search(pattern, text):
        print(skill)
        resume_vector.append(1)
    else:
        resume_vector.append(0)

# JD skills (example)
jd_skills = ["python", "sql", "docker","go", "kubernetes","redis","html","css","git"]

# Convert JD skills into a vector
jd_vector = []

for skill in skillset:
    if skill in jd_skills:
        jd_vector.append(1)
    else:
        jd_vector.append(0)

# Convert to NumPy arrays
resume = np.array(resume_vector)
jd = np.array(jd_vector)

# Dot product
matched = np.sum(resume * jd)

# JD skill coverage
similarity = (matched / len(jd)) * 100

print("Resume vector:", resume)
print("JD vector:", jd)
print("Matched skills:", matched)
print(f"JD skill coverage: {similarity:.2f}%")

# resume = np.array([1, 1, 1, 0])
# jd = np.array([1, 1, 0, 0])
# matched=np.sum(resume*jd)
# dot_product = np.dot(resume, jd)
magnitude_resume=np.linalg.norm(resume) #for magnitude numpy built in linalg.norm()
magnitude_jd=np.linalg.norm(jd)
print("Cosine Similarity: ",matched/(magnitude_resume*magnitude_jd))

#TF-IDF #how repeatedly a word has seen in a document 
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
resume="Experience in Python SQL Docker and redis worked for 2 year in a startup"
jd = """
Looking for a Java developer with Spring Boot,
Microservices, MongoDB and AWS experience.
"""
document=[resume,jd]
tfidf=TfidfVectorizer()
vectors=tfidf.fit_transform(document)
similarity=cosine_similarity(vectors[0],vectors[1])
print(tfidf.get_feature_names_out())
print(vectors.toarray())
print(similarity[0][0])