import hmac
import json
import secrets
import os
import uuid
from datetime import datetime, timezone
from flask import Flask, flash, redirect, render_template, request, session, url_for

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from db import get_conn, init_db
from services.llm_client import TRACKS, evaluate_answer, generate_questions
from services.tamil import tamil
from services.parser import parse_resume_upload

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
init_db()


@app.context_processor
def branding():
    return {"owner": "Chandrarogan.R", "college": "Ramakrishna Mission Polytechnic College (Computer Department)", "tracks": TRACKS}


def _load_session_row(session_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not row:
        return None
    item = dict(row)
    item["skills"] = json.loads(item["skills_json"])
    item["questions"] = json.loads(item["questions_json"])
    item["answers"] = json.loads(item["answers_json"])
    return item


@app.route("/")
def index():
    active_id = session.get("active_interview_id")
    llm_mode = "Live LLM API" if os.environ.get("LLM_API_KEY", "").strip() else "Offline Rubric Fallback"
    return render_template("index.html", active_id=active_id, llm_mode=llm_mode)


@app.route("/start", methods=["POST"])
def start_interview():
    candidate_name = request.form.get("candidate_name", "").strip() or "Chandrarogan.R"
    target_role = request.form.get("target_role", "").strip() or "Junior Software Engineer"
    experience_level = request.form.get("experience_level", "Fresher (0-1 yr)").strip()
    uploaded = request.files.get("resume")
    pasted_resume = request.form.get("resume_text", "").strip()

    track = request.form.get("track", "")

    try:
        if track not in TRACKS:
            raise ValueError("Select an interview track.")
        if uploaded and uploaded.filename:
            parsed = parse_resume_upload(uploaded.filename, uploaded.read(), track)
        elif pasted_resume:
            parsed = parse_resume_upload("pasted_resume.txt", pasted_resume.encode("utf-8"), track)
        else:
            raise ValueError("Upload a .pdf/.txt resume or paste a short resume summary.")
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))

    questions = generate_questions(
        role=target_role,
        experience_level=experience_level,
        skills=parsed["skills"],
        resume_text=parsed["text"],
        track=track,
        projects=parsed["projects"],
        count=4,
    )
    interview_id = uuid.uuid4().hex[:10]
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO sessions (
                id, candidate_name, target_role, experience_level,
                resume_filename, resume_excerpt, skills_json,
                questions_json, answers_json, status, overall_score, created_at, track
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                interview_id,
                candidate_name,
                target_role,
                experience_level,
                parsed["filename"],
                parsed["excerpt"],
                json.dumps(parsed["skills"]),
                json.dumps(questions),
                json.dumps([]),
                "in_progress",
                None,
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                track,
            ),
        )

    session["active_interview_id"] = interview_id
    session["current_question_index"] = 0
    return redirect(url_for("interview_room", interview_id=interview_id))


@app.route("/interview/<interview_id>", methods=["GET", "POST"])
def interview_room(interview_id: str):
    record = _load_session_row(interview_id)
    if not record:
        flash("Interview session not found.", "error")
        return redirect(url_for("index"))

    questions = record["questions"]
    answers = record["answers"]
    answered_ids = {a["question_id"] for a in answers}

    if request.method == "POST":
        qid = int(request.form.get("question_id", 0))
        answer_text = request.form.get("answer_text", "").strip()
        if len(answer_text) < 8:
            flash("Write at least a sentence before submitting your answer.", "error")
            return redirect(url_for("interview_room", interview_id=interview_id))

        q_obj = next((q for q in questions if q["id"] == qid), None)
        if q_obj and qid not in answered_ids:
            feedback = evaluate_answer(q_obj, answer_text)
            answers.append({"body_language": request.form.get("body_notes", "")[:600], "question_id": qid, "answer": answer_text, **feedback})
            answered_ids.add(qid)
            is_done = len(answers) >= len(questions)
            overall = round(sum(a["score"] for a in answers) / len(answers), 1) if is_done else None
            with get_conn() as conn:
                conn.execute(
                    "UPDATE sessions SET answers_json = ?, status = ?, overall_score = ? WHERE id = ?",
                    (
                        json.dumps(answers),
                        "completed" if is_done else "in_progress",
                        overall,
                        interview_id,
                    ),
                )
            session["current_question_index"] = len(answers)
            if is_done:
                return redirect(url_for("done"))
        return redirect(url_for("interview_room", interview_id=interview_id))

    next_q = next((q for q in questions if q["id"] not in answered_ids), None)
    if next_q is None:
        return redirect(url_for("done"))

    return render_template(
        "interview.html",
        record=record,
        question=next_q,
        question_ta=tamil(next_q),
        step=len(answers) + 1,
        total=len(questions),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = os.environ.get("ADMIN_USERNAME") or "admin"
        password = os.environ.get("ADMIN_PASSWORD") or "Chandru@Admin2026"
        ok_user = hmac.compare_digest(request.form.get("username", "").encode(), user.encode())
        ok_password = hmac.compare_digest(request.form.get("password", "").encode(), password.encode())
        if ok_user and ok_password:
            session.clear()
            session["is_admin"] = True
            return redirect(url_for("dashboard"))
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/done")
def done():
    return render_template("done.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("is_admin"):
        return redirect(url_for("login"))
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM sessions ORDER BY created_at DESC").fetchall()

    sessions_list = []
    for r in rows:
        d = dict(r)
        d["skills"] = json.loads(d["skills_json"])
        d["questions"] = json.loads(d["questions_json"])
        d["answers"] = json.loads(d["answers_json"])
        sessions_list.append(d)

    selected_id = request.args.get("session_id")
    selected = next((s for s in sessions_list if s["id"] == selected_id), None)
    if not selected and sessions_list:
        selected = sessions_list[0]

    avg_clarity = avg_depth = avg_structure = 0.0
    if selected and selected["answers"]:
        n = len(selected["answers"])
        avg_clarity = round(sum(a["clarity"] for a in selected["answers"]) / n, 1)
        avg_depth = round(sum(a["technical_depth"] for a in selected["answers"]) / n, 1)
        avg_structure = round(sum(a["structure"] for a in selected["answers"]) / n, 1)

    return render_template(
        "dashboard.html",
        sessions=sessions_list,
        selected=selected,
        avg_clarity=avg_clarity,
        avg_depth=avg_depth,
        avg_structure=avg_structure,
    )


if __name__ == "__main__":
    app.run()
