# Resu AI — Resume Screening & Job Matching System

A Python-based resume screening and job matching system that analyzes PDF resumes against job descriptions using skill-based matching and machine learning.

## Overview

Resu AI aims to simplify the initial resume screening process by extracting candidate information, identifying relevant skills, and evaluating how closely a resume aligns with a given job description.

The project combines rule-based skill matching with a machine learning classification approach to evaluate resume–job description relevance.

## Features

- **PDF Resume Parsing:** Extracts text from PDF resumes using PyPDF.
- **Skill Extraction:** Identifies technical skills using regex-based text processing and a predefined skill vocabulary.
- **Skill Matching:** Compares resume skills against job description requirements.
- **Skill Gap Analysis:** Identifies matched and missing skills.
- **JD Skill Coverage:** Calculates the percentage of required job description skills found in a resume.
- **ML-Based Relevance Prediction:** Uses TF-IDF and Logistic Regression to classify resume–job description relevance.
- **Probability-Based Scoring:** Uses model prediction probabilities as a relevance signal.
- **Model Evaluation:** Evaluates classification performance using accuracy, precision, recall, and F1-score.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Text Vectorization | TF-IDF |
| Classification | Logistic Regression |
| PDF Processing | PyPDF |
| Text Processing | Regular Expressions |

## System Workflow
![alt text](image.png)

## Machine Learning Pipeline

The machine learning component follows these steps:

1. **Dataset Preparation:** Created a resume–job description dataset for relevance classification.
2. **Text Vectorization:** Applied TF-IDF to convert textual data into numerical feature representations.
3. **Model Training:** Trained a Logistic Regression classifier on the prepared dataset.
4. **Prediction:** Generated relevance predictions for resume–job description pairs.
5. **Probability Scoring:** Used `predict_proba()` to obtain relevance probabilities.
6. **Evaluation:** Assessed model performance using accuracy, precision, recall, and F1-score.

## Skill Matching Approach

The skill matching component uses a predefined vocabulary of technical skills.

Both resume content and job description requirements are represented as binary feature vectors.

The system uses vector intersection to identify common skills and calculate skill coverage.

**Outputs include:**
- Matched skills
- Missing skills
- Skill coverage percentage

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/adi-shrivastava/Resu-AI.git
cd Resu-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install pandas numpy scikit-learn pypdf
```

## Project Status

Resu AI is currently under development.

Implemented components include PDF text extraction, skill identification, binary vector-based skill matching, TF-IDF feature extraction, Logistic Regression classification, and model evaluation.

Future development includes integrating the existing processing and scoring pipeline into a FastAPI backend and building an end-to-end application.

## Future Improvements

- FastAPI integration for exposing the processing pipeline through REST APIs.
- End-to-end resume screening workflow.
- Improved skill extraction and matching.
- Expanded training dataset and model evaluation.
- Candidate ranking based on combined relevance signals.

## Author

**Adi Shrivastava**

- GitHub: [adi-shrivastava](https://github.com/adi-shrivastava)

---

*Resu AI is an independent machine learning project focused on practical applications of NLP, text processing, and resume–job matching.*