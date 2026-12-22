import json
import os
import re
import urllib.error
import urllib.request


def _call_openai_compatible(system_prompt: str, user_prompt: str) -> dict | None:
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    if not api_key:
        return None

    api_url = os.environ.get("LLM_API_URL", "https://api.openai.com/v1/chat/completions").strip()
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini").strip()

    payload = {
        "model": model,
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"]
            return json.loads(content)
    except (OSError, KeyError, IndexError, TypeError, ValueError):
        return None


# skill: (question, key terms, sample answer)
BANK = {
 "TCP/IP": ("A PC can ping an IP address but a TCP application will not connect. How do you troubleshoot it?", "port,handshake,firewall,service", "Ping only proves IP reachability. I check the service is listening on the port, test the port, check firewall rules, then capture the TCP handshake."),
 "OSI Model": ("A user has no internet. Walk through your checks layer by layer.", "physical,data,network,application", "I start at the physical layer (cable, link light), then data link (switch port, VLAN), network (IP, gateway, ping), transport (ports) and application (DNS, browser)."),
 "DNS": ("A website opens by IP address but not by name. What do you check?", "nslookup,server,record,cache", "This points to DNS. I check the configured DNS server, run nslookup, compare with another server, verify the record and flush the cache."),
 "DHCP": ("A PC gets a 169.254.x.x address. Explain why and how you fix it.", "APIPA,scope,discover,relay", "APIPA means no DHCP reply. I check link and VLAN, the server and its free scope, and a relay if the server is on another subnet, then renew and confirm the Discover-Offer-Request-Acknowledge exchange."),
 "Subnetting": ("Split 192.168.10.0/24 into four equal subnets. Give the mask, ranges and hosts.", "/26,255.255.255.192,62,broadcast", "Use /26, mask 255.255.255.192. Subnets start at .0, .64, .128 and .192. Each has 62 usable hosts; the last address in each block is broadcast."),
 "VLAN": ("Two PCs in different VLANs cannot communicate. How do you set up and verify communication?", "trunk,access,gateway,routing", "Assign access ports to VLANs, configure an 802.1Q trunk to a router or layer 3 switch, set a gateway per VLAN for inter-VLAN routing, then verify with show vlan brief and ping."),
 "Routing": ("Two LANs on two routers cannot reach each other. What do you configure and check?", "route,gateway,table,ping", "I check interfaces are up, PC gateways, and each routing table. I add a static route or OSPF in both directions, then verify with ping and traceroute."),
 "Switching": ("How does a switch learn addresses, and how do you find a looping or faulty port?", "MAC,table,STP,port", "A switch stores source MAC addresses in its table. For faults I check port status and counters, the MAC table for flapping, and confirm STP is running."),
 "Firewall": ("Web browsing works but SSH to a server is blocked. How do you fix it safely?", "rule,port,22,log", "I check logs and rule order, then allow TCP port 22 only from the admin subnet, keep the default deny, and test from allowed and blocked hosts."),
 "Cisco Packet Tracer": ("Describe how you would build and test a two-VLAN network in Packet Tracer.", "topology,trunk,simulation,ping", "I draw the topology, assign addresses, create VLANs and a trunk, add inter-VLAN routing, then test with ping and use Simulation mode to trace failures."),
 "Linux Networking": ("A Linux server cannot reach the gateway. Which commands do you run?", "ip,ping,route,ss", "I run ip addr and ip link, then ip route, ping the gateway, check ip neigh, and use ss -tulpn and firewall rules for service problems."),
 "Python": ("Write a way to remove duplicates from a list while keeping order, and explain it.", "set,loop,order,list", "Loop through the list, keep a set of seen items and append only new ones. It keeps order and runs in linear time for hashable items."),
 "C": ("What is a memory leak in C? Show how you avoid one.", "malloc,free,pointer,NULL", "It is allocated memory never released. Check malloc for NULL, call free on every exit path, then set the pointer to NULL."),
 "C++": ("How do constructors and destructors help manage resources in C++?", "destructor,scope,RAII,smart", "With RAII the constructor acquires a resource and the destructor releases it when the object leaves scope. Smart pointers do this for memory."),
 "Java": ("Explain method overloading and overriding with an example.", "parameters,inheritance,runtime,compile", "Overloading is the same name with different parameters, resolved at compile time. Overriding redefines an inherited method and is chosen at runtime."),
 "HTML": ("How would you build an accessible login form?", "label,input,required,method", "Use a form with method post, a label tied to each input, correct input types, required attributes and a submit button."),
 "CSS": ("A page breaks on mobile screens. How do you debug and fix it?", "media,flex,width,devtools", "I inspect it in devtools, replace fixed widths with flexible ones, use flex or grid and add a media query, then retest."),
 "JavaScript": ("A button click does nothing. How do you debug it?", "console,event,listener,error", "I check the console for errors, confirm the script loads after the element, verify the event listener and selector, then set a breakpoint."),
 "Flask": ("Your Flask route returns a 500 error. How do you find and fix it?", "log,traceback,route,test", "I read the traceback in the log, reproduce with the same input, check the route and template, fix it and add a test."),
 "SQL": ("How do you find duplicate email addresses in a users table?", "GROUP,HAVING,COUNT,UNIQUE", "SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1; then clean the data and add a UNIQUE constraint."),
 "MySQL": ("A MySQL query has become slow. What do you do?", "EXPLAIN,index,WHERE,rows", "I run EXPLAIN, check rows scanned, add an index on filtered or joined columns, select only needed columns and compare timings."),
 "SQLite": ("How do you safely insert user input into SQLite from Python?", "parameter,placeholder,injection,commit", "Use parameter placeholders, never string formatting, to prevent SQL injection, then commit and handle errors."),
 "Git": ("You and a teammate changed the same lines. How do you resolve it?", "conflict,pull,commit,branch", "Pull or merge the branch, edit the conflict markers together, test, then add and commit the resolution."),
 "REST API": ("Design REST endpoints to manage student records.", "GET,POST,DELETE,status", "GET and POST /students, then GET, PUT and DELETE /students/<id>, with input validation and status codes such as 201, 400 and 404."),
}
TRACKS = {"network": "Network Side", "software": "Software Side"}


def _item(n, category, question, terms, sample):
    return {"id": n, "category": category, "question": question,
            "expected_points": terms.split(","), "sample_answer": sample}


def generate_questions(role, experience_level, skills, resume_text, track, projects, count=4):
    system_prompt = (
        f"You interview a Computer Department diploma student on the {TRACKS[track]} track. "
        "Ask practical questions that name the detected skills and reference the resume projects. "
        + ("Cover troubleshooting and network setup. " if track == "network" else
           "Cover coding, databases, debugging and project design. ")
        + "Return strict JSON: {\"questions\": [{\"category\": str, \"question\": str, "
        "\"expected_points\": [3 short strings], \"sample_answer\": str, \"question_ta\": Tamil translation}]}."
    )
    live = _call_openai_compatible(system_prompt, json.dumps({
        "track": TRACKS[track], "role": role, "level": experience_level, "skills": skills,
        "projects": projects, "resume": resume_text[:1500], "count": count}))
    try:
        items = [_item(i, str(q["category"]), str(q["question"]),
                       ",".join(map(str, q["expected_points"])), str(q["sample_answer"]))
                 for i, q in enumerate(live["questions"][:count], 1)]
        for item, q in zip(items, live["questions"]):
            item["question_ta"] = str(q.get("question_ta", ""))
        if len(items) == count:
            return items
    except (KeyError, TypeError):
        pass

    # Offline: prefer a project that mentions one of the detected skills
    project, main = None, skills[0]
    for line in projects:
        hit = next((s for s in skills if s.split()[-1].lower() in line.lower() or s.lower() in line.lower()), None)
        if hit:
            project, main = line, hit
            break
    project = project or (projects[0] if projects else None)
    intro = f'Your resume says: "{project}" ' if project else "Choose one lab or project. "
    if track == "network":
        first = f"How was {main} set up or used there, and how did you test connectivity?"
        terms = "topology,configure,test,fixed"
    else:
        first = f"Explain the design, your use of {main}, the data flow and one bug you fixed."
        terms = "design,database,bug,tested"
    out = [_item(1, "Project / Lab", intro + first, terms,
                 f"State the goal, your own part, how {main} was used, one real problem, the fix and how you verified it.")]
    for skill in (skills[1:] + skills[:1])[:count - 1]:
        q, t, a = BANK[skill]
        out.append(_item(len(out) + 1, skill, f"[{skill}] {q}", t, a))
    while len(out) < count:
        skill = skills[len(out) % len(skills)]
        out.append(_item(len(out) + 1, "Troubleshooting" if track == "network" else "Debugging",
                         f"Describe a fault involving {skill} and how you would isolate and fix it.",
                         "symptom,check,fix,verify",
                         f"Describe the symptom, check the {skill} basics one at a time, apply one fix and verify it."))
    return out


def evaluate_answer(question_obj, answer_text):
    expected = question_obj.get("expected_points", [])
    sample = question_obj.get("sample_answer") or "Explain the steps, the reason for each, and how you verify."
    live = _call_openai_compatible(
        "Grade this interview answer. Return strict JSON with clarity, technical_depth, structure "
        "(integers 1-10), strengths, improvements (lists of 2 strings), sample_better_answer (string).",
        json.dumps({"question": question_obj["question"], "expected_points": expected,
                    "candidate_answer": answer_text}))
    try:
        marks = {k: min(10, max(1, int(live[k]))) for k in ("clarity", "technical_depth", "structure")}
        feedback = {"strengths": [str(x) for x in live["strengths"]],
                    "improvements": [str(x) for x in live["improvements"]],
                    "sample_better_answer": str(live["sample_better_answer"])}
    except (KeyError, TypeError, ValueError):
        low = answer_text.lower()
        words = [w.strip(".,!?") for w in low.split()]
        hit = [p for p in expected if re.search(r"(?<!\w)" + re.escape(p.lower()), low)]
        missed = [p for p in expected if p not in hit]
        links = sum(w in words for w in ("first", "then", "because", "finally", "next", "after", "verify", "test", "முதலில்", "பிறகு", "ஏனெனில்", "அடுத்து"))
        marks = {"clarity": min(9, 3 + len(words) // 8),
                 "technical_depth": 2 + round(8 * len(hit) / max(1, len(expected))),
                 "structure": min(9, 4 + 2 * links)}
        feedback = {
            "strengths": [f"Key terms used: {', '.join(hit)}." if hit else "You attempted the question.",
                          "Steps are linked clearly." if links else "Your answer is direct."],
            "improvements": [f"Cover: {', '.join(missed)}." if missed else "Add a real example from your lab or project.",
                             "Order it as check, action, then verification."],
            "sample_better_answer": sample}
    return {"score": round(sum(marks.values()) / 3, 1), **marks, **feedback}
