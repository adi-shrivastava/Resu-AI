import json
import sqlite3
from pathlib import Path
from typing import Any


class Database:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def init_schema(self):
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'candidate',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    raw_text TEXT NOT NULL,
                    skills TEXT,
                    experience_years REAL,
                    education TEXT,
                    source_file_ref TEXT,
                    embedding TEXT
                );
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    raw_text TEXT NOT NULL,
                    required_skills TEXT,
                    preferred_skills TEXT,
                    min_experience_years REAL,
                    required_education TEXT,
                    embedding TEXT
                );
                CREATE TABLE IF NOT EXISTS match_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER,
                    candidate_id INTEGER,
                    semantic_score REAL,
                    skills_score REAL,
                    experience_score REAL,
                    education_score REAL,
                    composite_score REAL,
                    matched_skills TEXT,
                    missing_skills TEXT,
                    explanation TEXT,
                    explanation_source TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def insert_candidate(self, data: dict[str, Any]) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO candidates
                (name, raw_text, skills, experience_years, education, source_file_ref, embedding)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["name"], data["raw_text"], json.dumps(data["skills"]),
                    data["experience_years"], json.dumps(data["education"]),
                    data["source_file_ref"], json.dumps(data["embedding"]),
                ),
            )
            return int(cursor.lastrowid)

    def insert_job(self, data: dict[str, Any]) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO jobs
                (title, raw_text, required_skills, preferred_skills, min_experience_years,
                 required_education, embedding)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["title"], data["raw_text"], json.dumps(data["required_skills"]),
                    json.dumps(data["preferred_skills"]), data["min_experience_years"],
                    data["required_education"], json.dumps(data["embedding"]),
                ),
            )
            return int(cursor.lastrowid)

    def get_job(self, job_id: int):
        with self.connect() as connection:
            row = connection.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
            return dict(row) if row else None

    def list_candidates(self):
        with self.connect() as connection:
            return [dict(row) for row in connection.execute("SELECT * FROM candidates").fetchall()]

    def save_match_result(self, data: dict[str, Any]):
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO match_results
                (job_id, candidate_id, semantic_score, skills_score, experience_score,
                 education_score, composite_score, matched_skills, missing_skills,
                 explanation, explanation_source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["job_id"], data["candidate_id"], data["semantic_score"],
                    data["skills_score"], data["experience_score"], data["education_score"],
                    data["composite_score"], json.dumps(data["matched_skills"]),
                    json.dumps(data["missing_skills"]), data["explanation"],
                    data["explanation_source"],
                ),
            )

    def create_user(self, name: str, email: str, password_hash: str, role: str) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, email.lower(), password_hash, role),
            )
            return int(cursor.lastrowid)

    def get_user_by_email(self, email: str):
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email.lower(),),
            ).fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: int):
        with self.connect() as connection:
            row = connection.execute(
                "SELECT id, name, email, role, created_at FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            return dict(row) if row else None

    def create_session(self, session_id: str, user_id: int):
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO sessions (id, user_id) VALUES (?, ?)",
                (session_id, user_id),
            )

    def get_session_user(self, session_id: str):
        if not session_id:
            return None
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT users.id, users.name, users.email, users.role, users.created_at
                FROM sessions
                JOIN users ON users.id = sessions.user_id
                WHERE sessions.id = ?
                """,
                (session_id,),
            ).fetchone()
            return dict(row) if row else None

    def delete_session(self, session_id: str):
        if not session_id:
            return
        with self.connect() as connection:
            connection.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

    def dashboard_summary(self):
        with self.connect() as connection:
            candidates = connection.execute("SELECT COUNT(*) FROM candidates").fetchone()[0]
            jobs = connection.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            matches = connection.execute("SELECT COUNT(*) FROM match_results").fetchone()[0]
            users = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            latest_jobs = [
                dict(row)
                for row in connection.execute(
                    "SELECT id, title, raw_text, required_skills FROM jobs ORDER BY id DESC LIMIT 5"
                ).fetchall()
            ]
            latest_matches = [
                dict(row)
                for row in connection.execute(
                    """
                    SELECT match_results.id, match_results.job_id, match_results.composite_score,
                           match_results.created_at, candidates.name AS candidate_name,
                           jobs.title AS job_title
                    FROM match_results
                    JOIN candidates ON candidates.id = match_results.candidate_id
                    JOIN jobs ON jobs.id = match_results.job_id
                    ORDER BY match_results.id DESC
                    LIMIT 5
                    """
                ).fetchall()
            ]
            return {
                "candidate_count": candidates,
                "job_count": jobs,
                "match_count": matches,
                "user_count": users,
                "latest_jobs": latest_jobs,
                "latest_matches": latest_matches,
            }
