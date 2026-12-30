import sqlite3, os, smtplib
from email.mime.text import MIMEText
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from auth import login_officer, verify_token
from ai_helper import check_eligibility, get_summary, get_advisory
load_dotenv()

app = Flask(__name__)
OFFICER_CODE = os.getenv("OFFICER_CODE", "BRIGHT2027")
DB = "brightpath.db"

def get_db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init_db():
    c = get_db()
    c.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT, email TEXT, programme TEXT,
        qualification TEXT, motivation TEXT, cohort TEXT,
        eligibility TEXT, eligibility_reason TEXT, status TEXT DEFAULT 'Received',
        officer_reason TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS cohorts (
        programme TEXT, cohort_name TEXT, capacity INTEGER, enrolled INTEGER DEFAULT 0,
        PRIMARY KEY (programme, cohort_name))""")
    # Seed cohorts - capacity rule from PDF
    for prog, name, cap in [("Data Analytics","DA-Cohort-1",2),("Cybersecurity","CY-Cohort-1",2),("AI Automation","AI-Cohort-1",2)]:
        c.execute("INSERT OR IGNORE INTO cohorts VALUES (?,?,?,0)", (prog, name, cap))
    c.commit(); c.close()
init_db()

def send_email(to, subject, body):
    sender = os.getenv("SENDER_EMAIL"); pwd = os.getenv("SENDER_PASSWORD")
    if not sender or not pwd:
        print(f"[EMAIL SKIPPED] To {to}: {subject}"); return False
    try:
        msg = MIMEText(body); msg["Subject"]=subject; msg["From"]=sender; msg["To"]=to
        with smtplib.SMTP_SSL("smtp.gmail.com",465) as s:
            s.login(sender,pwd); s.sendmail(sender,to,msg.as_string())
        return True
    except Exception as e: print(e); return False

@app.route("/api/apply", methods=["POST"])
def apply():
    d = request.get_json(force=True)
    if not d.get("full_name") or not d.get("email") or not d.get("programme"):
        return jsonify({"error":"Missing required fields"}), 400
    if "@" not in d["email"]:
        return jsonify({"error":"Invalid email"}), 400
    conn = get_db()
    # Duplicate: same email + programme, active case
    dup = conn.execute("SELECT * FROM applications WHERE email=? AND programme=? AND status NOT IN ('Rejected','Withdrawn')", (d["email"], d["programme"])).fetchone()
    if dup:
        conn.close(); return jsonify({"error":"Duplicate application","existing_id":dup["id"]}), 409
    elig, reason = check_eligibility(d["programme"], d.get("qualification",""), d.get("motivation",""))
    cur = conn.execute("INSERT INTO applications (full_name,email,programme,qualification,motivation,cohort,eligibility,eligibility_reason) VALUES (?,?,?,?,?,?,?,?)",
        (d["full_name"], d["email"], d["programme"], d.get("qualification",""), d.get("motivation",""), d.get("cohort","Cohort-1"), elig, reason))
    conn.commit(); app_id = cur.lastrowid; conn.close()
    return jsonify({"application_id": app_id, "eligibility": elig, "reason": reason}), 201

@app.route("/api/summary/<int:app_id>")
def summary(app_id):
    conn=get_db(); row=conn.execute("SELECT * FROM applications WHERE id=?", (app_id,)).fetchone(); conn.close()
    if not row: return jsonify({"error":"Not found"}), 404
    return jsonify(get_summary(dict(row), row["eligibility"], row["eligibility_reason"]))

@app.route("/api/ask", methods=["POST"])
def ask():
    d=request.get_json(force=True)
    return jsonify({"answer": get_advisory(d.get("question",""), d.get("programme","Data Analytics"))})

@app.route("/api/officer/login", methods=["POST"])
def officer_login():
    d=request.get_json(force=True)
    res=login_officer(d.get("email",""), d.get("password",""))
    if not res: return jsonify({"error":"Invalid login"}), 401
    return jsonify(res)

@app.route("/api/review/<int:app_id>", methods=["POST"])
def review(app_id):
    d=request.get_json(force=True)
    token=request.headers.get("Authorization","")
    payload=verify_token(token) if token else None
    if not payload and d.get("officer_code") != OFFICER_CODE:
        return jsonify({"error":"Unauthorized - Invalid token or officer code"}), 403
    officer_name = payload["name"] if payload else "Officer (Code Login)"
    if d.get("decision") not in ["Approve","Reject","Request Info"]:
        return jsonify({"error":"Invalid decision"}), 400
    conn=get_db(); row=conn.execute("SELECT * FROM applications WHERE id=?", (app_id,)).fetchone()
    if not row: conn.close(); return jsonify({"error":"Not found"}), 404

    # Placement + Capacity - only on Approve, only if seat exists
    final_status = d["decision"]
    cohort_info = None
    if d["decision"] == "Approve":
        cohort = conn.execute("SELECT * FROM cohorts WHERE programme=? AND enrolled < capacity LIMIT 1", (row["programme"],)).fetchone()
        if cohort:
            conn.execute("UPDATE cohorts SET enrolled=enrolled+1 WHERE programme=? AND cohort_name=?", (row["programme"], cohort["cohort_name"]))
            final_status = "Enrolled"
            cohort_info = cohort["cohort_name"]
        else:
            final_status = "Waitlisted"
    conn.execute("UPDATE applications SET status=?, officer_reason=? WHERE id=?", (final_status, d.get("reason",""), app_id))
    conn.commit(); conn.close()
    # Email notification
    send_email(row["email"], f"BrightPath - {final_status}", f"Hello {row['full_name']}, Your {row['programme']} application is now {final_status}. Officer: {officer_name}. Cohort: {cohort_info or 'N/A'}")
    return jsonify({"message": f"{final_status} by {officer_name}", "status": final_status, "cohort": cohort_info})

@app.route("/api/candidates")
def candidates():
    conn=get_db(); rows=conn.execute("SELECT id,full_name,email,programme,eligibility,status FROM applications").fetchall(); conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/followup")
def followup():
    conn=get_db(); rows=conn.execute("SELECT * FROM applications WHERE status IN ('Received','More Information Required')").fetchall(); conn.close()
    return jsonify({"pending_for_staff": len(rows), "candidates": [dict(r) for r in rows]})

@app.route("/")
def home(): return send_from_directory("frontend", "index.html")
@app.route("/<path:path>")
def static_files(path): return send_from_directory("frontend", path)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
