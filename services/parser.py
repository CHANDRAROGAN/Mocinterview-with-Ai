import io
import re

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_BYTES = 2 * 1024 * 1024
B, E = r"(?<![\w+#])", r"(?![\w+#])"  # word edges that also work for C and C++

TRACK_SKILLS = {
    "network": {
        "TCP/IP": r"TCP\s*/\s*IP|TCP|UDP", "OSI Model": r"OSI", "DNS": r"DNS", "DHCP": r"DHCP",
        "Subnetting": r"subnet(?:s|ting)?|CIDR|VLSM", "VLAN": r"VLANs?", "Routing": r"routing|routers?|OSPF|RIP",
        "Switching": r"switching|switch(?:es)?|STP", "Firewall": r"firewalls?|ACLs?",
        "Cisco Packet Tracer": r"Packet\s+Tracer",
        "Linux Networking": r"Linux\s+network(?:ing)?|Linux|iptables|ifconfig",
    },
    "software": {
        "Python": r"Python", "C": r"C(?![-']|\.\s?[A-Z][a-z])", "C++": r"C\+\+", "Java": r"Java",
        "HTML": r"HTML5?", "CSS": r"CSS3?", "JavaScript": r"JavaScript", "Flask": r"Flask", "SQL": r"SQL",
        "MySQL": r"MySQL", "SQLite": r"SQLite3?", "Git": r"Git", "REST API": r"REST(?:ful)?(?:\s+APIs?)?",
    },
}
ACTION = r"\b(project|lab|built|developed|designed|configured|implemented|created)"


def detect_skills(text: str, track: str) -> list[str]:
    found = []
    for name, pattern in TRACK_SKILLS[track].items():
        # "C" and "REST" must be capitals, or ordinary words would match
        flags = 0 if name in ("C", "REST API") else re.IGNORECASE
        if re.search(f"{B}(?:{pattern}){E}", text, flags):
            found.append(name)
    return found


def extract_projects(text: str) -> list[str]:
    parts = re.split(r"[\r\n•]+|(?<=[.!?])\s+(?=[A-Z])", text)
    lines = [re.sub(r"\s+", " ", p).strip(" -*\t") for p in parts]
    return [l[:160] for l in lines if len(l) >= 20 and re.search(ACTION, l, re.IGNORECASE)][:5]


def parse_resume_upload(filename: str, raw_bytes: bytes, track: str) -> dict:
    ext = "." + filename.lower().rsplit(".", 1)[-1] if "." in (filename or "") else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Only .pdf and .txt files are supported.")
    if not raw_bytes:
        raise ValueError("The uploaded file is empty.")
    if len(raw_bytes) > MAX_FILE_BYTES:
        raise ValueError("File exceeds the 2 MB size limit.")
    if ext == ".pdf":
        from pypdf import PdfReader
        try:
            text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw_bytes)).pages)
        except Exception as exc:
            raise ValueError("Could not read this PDF. Try a .txt file or paste the text.") from exc
    else:
        text = raw_bytes.decode("utf-8-sig", errors="replace")
    cleaned = re.sub(r"\s+", " ", text).strip()
    if len(cleaned) < 20:
        raise ValueError("Could not extract enough readable text from the resume.")
    skills = detect_skills(cleaned, track)
    if not skills:
        raise ValueError(f"No {track} skills found in the resume. Add them or choose the other track.")
    return {"filename": filename, "text": cleaned[:4000], "excerpt": cleaned[:260],
            "skills": skills, "projects": extract_projects(text)}
