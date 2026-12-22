import os
import json
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.environ.get("INTERVIEW_DB_PATH", os.path.join(os.path.dirname(__file__), "interviews.db"))


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                candidate_name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                resume_filename TEXT,
                resume_excerpt TEXT,
                skills_json TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                answers_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'in_progress',
                overall_score REAL,
                created_at TEXT NOT NULL
            )
            """
        )
        columns = [r["name"] for r in conn.execute("PRAGMA table_info(sessions)")]
        if "track" not in columns:  # upgrade old databases without losing sessions
            conn.execute("ALTER TABLE sessions ADD COLUMN track TEXT NOT NULL DEFAULT 'software'")
        _seed(conn)


def _seed(conn):
    q = {"id": 1, "category": "Subnetting", "question": "Split 192.168.10.0/24 into four equal subnets.",
         "expected_points": ["/26", "62", "broadcast"]}
    a = {"question_id": 1, "answer": "I use /26, so each of the four subnets has 62 usable hosts.",
         "score": 7.3, "clarity": 8, "technical_depth": 7, "structure": 7,
         "strengths": ["Correct prefix.", "Correct host count."],
         "improvements": ["List each address range.", "Name the broadcast addresses."],
         "sample_better_answer": "Use /26 (255.255.255.192). Blocks start at .0, .64, .128 and .192; broadcasts are .63, .127, .191 and .255."}
    conn.execute(
        "INSERT OR IGNORE INTO sessions (id, candidate_name, target_role, experience_level, resume_filename,"
        " resume_excerpt, skills_json, questions_json, answers_json, status, overall_score, created_at, track)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("demo-chandrarogan-01", "Chandrarogan.R", "Junior Network Technician", "Final-Year Diploma Student",
         "sample_resume.txt",
         "Sample: Diploma Computer Engineering student, Ramakrishna Mission Polytechnic College (Computer Department).",
         json.dumps(["Subnetting", "VLAN", "Cisco Packet Tracer"]), json.dumps([q]), json.dumps([a]),
         "completed", 7.3, datetime.now(timezone.utc).isoformat(timespec="seconds"), "network"))
