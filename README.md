# AI Mock Interview by Chandrarogan.R

Ramakrishna Mission Polytechnic College (Computer Department). Tracks: Network Side and Software Side.

A portfolio-ready Python (Flask) web app combining `.pdf`/`.txt` resume parsing, structured JSON LLM prompts (with an automatic offline rubric fallback), Flask session state + SQLite storage, and a feedback dashboard.

## Run Locally
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser. Leave `LLM_API_KEY` blank for offline rubric scoring, or copy `.env.example` to `.env` to use an OpenAI-compatible API key.

## Face-to-face mode
Use Chrome or Edge and allow camera and microphone. The camera is a live preview only and is not recorded. Voice typing is handled by the browser and needs internet; typing works offline.

## Tamil and body language
Switch English / Tamil in the interview room (Edge is recommended for a Tamil voice). The posture check uses MediaPipe, loaded from the internet, and runs in your browser; video is not uploaded or saved. It is a rough guide only.

## Admin
Feedback is visible only after Admin Login (default admin / Chandru@Admin2026). Change it with ADMIN_PASSWORD in a .env file.
