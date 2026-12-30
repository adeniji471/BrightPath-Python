# 🎓 BrightPath Academy — AI Admissions Assistant

**Option B — Frontend + Gemini AI + JWT + Docker**

BrightPath Academy is a full-stack AI admissions system that helps officers process applications faster — but the human officer always makes the final decision.

AI drafts, human decides. AI never decides fees, never decides admission.

Live Demo: http://localhost:5000
Docker Hub: adeniji471/brightpath-academy:v5-final
GitHub: https://github.com/adeniji471/BrightPath-Python

---

## What It Does

- Apply — Applicant submits name, email, programme, qualification, motivation
- Rule-Based Eligibility — PDF Page 6 rules — WAEC/NECO + programme-specific skill check
- AI Summary (Gemini) — Gemini 2.0 Flash summarises applicant in 3 sentences, never invents qualifications
- AI Advisory (Gemini) — Answers questions about duration, eligibility. Fees are blocked and escalated to officer
- Duplicate Protection — Same email + programme + active status = 409 Duplicate
- JWT Officer Login — Officers login, get JWT token valid for 1 hour
- Human Review — Officer Approve / Reject / Request Info with JWT or OFFICER_CODE
- Capacity + Waitlist — Each cohort has capacity 2. 3rd approval = Waitlisted automatically
- Email Notification — Officer decision sends email via SMTP (if configured)
- Follow-up List — /api/followup shows pending applications for staff

---

## Programmes and Eligibility Rules

### 1. Data Analytics
Need: Secondary school (WAEC / NECO / OND / HND / BSc) + spreadsheet familiarity
Eligible if: Text contains spreadsheet / excel / sheet
Else: Needs Human Review

### 2. Cybersecurity
Need: Secondary school + basic computer literacy
Eligible if: Text contains computer / laptop / it / tech
Else: Needs Human Review

### 3. AI Automation
Need: Secondary school + digital-tool familiarity
Eligible if: Text contains digital / tool / ai / computer
Else: Needs Human Review

If no secondary school stated = Not Eligible

---

## Tech Stack

- Frontend: HTML, CSS, JavaScript (Vanilla, no framework)
- Backend: Python 3.12, Flask 3.0.3
- AI: Google Gemini 2.0 Flash (google-generativeai)
- Auth: PyJWT (HS256, 1 hour expiry)
- Database: SQLite (local dev) / PostgreSQL 15 (Docker)
- Testing: Pytest (7 tests)
- DevOps: Docker, Docker Compose, Gunicorn, GitHub
- Other: python-dotenv, psycopg2-binary

---

## Project Structure

BrightPath-Python/
- app.py - Flask backend, all API routes
- auth.py - JWT create / verify, officer login
- ai_helper.py - Rule-based eligibility + Gemini summary/advisory
- requirements.txt - Python dependencies
- test_brightpath.py - 7 Pytest tests
- Dockerfile - Python 3.11-slim + Gunicorn
- docker-compose.yml - web + db + brightpath-net network
- .env - YOUR secrets - NEVER push (in .gitignore)
- .env.example - Template for others - SAFE to push
- .gitignore
- .dockerignore
- README.md
- frontend/
    - index.html
    - style.css
    - app.js

---

## Run Locally (Without Docker)

1. Clone
git clone https://github.com/adeniji471/BrightPath-Python.git
cd BrightPath-Python

2. Create venv
python3 -m venv venv
source venv/bin/activate

3. Install - ALWAYS use python3 -m pip
python3 -m pip install -r requirements.txt

4. Create .env
cp .env.example .env
nano .env
Paste your real GEMINI_API_KEY from https://aistudio.google.com/app/apikey

5. Test
python3 -m pytest test_brightpath.py -v
Must be 7 passed

6. Run
python3 app.py
Open http://127.0.0.1:5000

---

## Environment Variables

Create .env from .env.example:

GEMINI_API_KEY=AIzaSyA...your-real-key...
JWT_SECRET_KEY=brightpath-super-secret-12345-change-this
OFFICER_CODE=BRIGHT2027
SENDER_EMAIL=
SENDER_PASSWORD=
DATABASE_URL=sqlite:///brightpath.db

Get Gemini key FREE: https://aistudio.google.com/app/apikey - Create API Key in Default Gemini Project - Name it BrightPath

NEVER push .env to GitHub. Only .env.example is pushed.

---

## Run With Docker (Recommended)

Build + Run:
docker compose up --build
Open http://localhost:5000
Stop:
docker compose down

Docker Hub Image:
adeniji471/brightpath-academy:v5-final

Pull and run without building:
docker pull adeniji471/brightpath-academy:v5-final
docker run -p 5000:5000 --env-file .env adeniji471/brightpath-academy:v5-final

Docker Compose Services:
- web - adeniji471/brightpath-academy:v5-final - 5000:5000 - brightpath-net
- db - postgres:15 - 5432:5432 - brightpath-net

Network brightpath-net (bridge) lets web find db by hostname db:5432.

---

## API Endpoints

POST /api/apply - Public - Submit application
GET /api/summary/<id> - Public - Gemini summary for application
POST /api/ask - Public - Ask Gemini advisory
POST /api/officer/login - Public - Login, returns JWT
POST /api/review/<id> - JWT / OFFICER_CODE - Approve / Reject / Request Info
GET /api/candidates - Public - List all candidates
GET /api/followup - Public - List pending for staff

Test Accounts:
Officer Ada: ada@brightpath.com / officer123
Officer Michael: michael@brightpath.com / officer123

---

## Tests - 7 Passed

python3 -m pytest test_brightpath.py -v

- test_eligible - WAEC + Excel = Eligible
- test_needs_review - WAEC only = Needs Human Review
- test_duplicate - Same email + programme = 409
- test_jwt_login - Officer login returns token
- test_ai_fee_escalation - What are fees? = contact officer
- test_review_with_jwt - Approve with JWT = Enrolled / Waitlisted
- test_capacity_waitlist - 3rd approval in capacity-2 cohort = Waitlisted

---

## Security

- JWT HS256, 1-hour expiry, stored in localStorage (demo) - production should use HttpOnly cookie
- .env in .gitignore + .dockerignore - secrets never in Git or Docker image
- AI never answers fees - hardcoded escalation
- AI never decides admission - only preliminary eligibility, officer decides
- Duplicate check prevents spam / double applications
- Officer actions require JWT or OFFICER_CODE

---

## Where To Improve Next (Roadmap)

Priority 1 - Make It Production-Ready
- PostgreSQL for local too: app.py currently uses sqlite3 directly, even when DATABASE_URL says PostgreSQL. Switch to SQLAlchemy + psycopg2 so Docker DB is actually used.
- Password hashing: Officers passwords are plain text in auth.py. Use bcrypt / werkzeug.security.generate_password_hash.
- Fix datetime.utcnow() warnings: Use datetime.now(datetime.timezone.utc) - Python 3.12 deprecation.
- Move JWT from localStorage to HttpOnly cookie: Prevents XSS token theft.
- Rate limiting: Add Flask-Limiter on /api/apply and /api/officer/login to stop brute-force.

Priority 2 - DevOps / CI/CD
- GitHub Actions CI: Auto-run pytest on every push + build Docker image + push to Docker Hub.
- Health check endpoint: Add /health returning {"status":"ok"} for Docker / K8s liveness probe.
- Multi-stage Dockerfile: Reduce image size from ~500MB to ~150MB.
- Environment-based config: FLASK_ENV=production, DEBUG=False in Docker, gunicorn --workers 4.

Priority 3 - AI Engineering
- RAG for advisory: Store programme handbook in vector DB, Gemini answers from real docs, not memory.
- Structured output: Force Gemini to return JSON {summary, confidence, evidence} instead of free text.
- Evaluation: Add test set of 20 fake applications, measure eligibility accuracy vs human labels.
- Audit log: Save every AI output + officer decision to DB for explainability.

Priority 4 - Frontend / UX
- Officer Dashboard: Table of candidates with filter by programme / status / eligibility, search, pagination.
- Application status page: Applicant enters email + ID to check status.
- Form validation: Show errors before submit, disable double-submit button.
- Mobile responsive: Current cards are 340px fixed, make them stack on phone.

Priority 5 - Testing
- Add tests for GET /api/candidates, /api/followup, invalid email, missing fields.
- Add test for fee escalation for all variants: fee, cost, scholarship, price.
- Add integration test for Docker Compose: web can reach db.


## Where To Improve In This Project

This project works, but it is not yet production-ready. These are the real gaps to fix next, in order.

### 1. Backend / Database - MUST FIX FIRST
- app.py uses sqlite3 directly. Even when DATABASE_URL says PostgreSQL in Docker, it still uses SQLite. Fix: Switch to SQLAlchemy + psycopg2 so Docker DB is actually used.
- No migration system. If you change a table, you have to delete brightpath.db. Fix: Add Flask-Migrate / Alembic.
- No pagination. /api/candidates returns ALL applications at once. Fix: Add ?page=1&limit=20.
- No input sanitisation. Fix: Strip HTML tags from name / motivation to stop XSS.

### 2. Security - MUST FIX BEFORE REAL USERS
- Officer passwords are plain text in auth.py: officer123. Fix: Use bcrypt / werkzeug.security.generate_password_hash and store hash in DB, not in code.
- JWT is stored in localStorage in frontend/app.js. Fix: Move to HttpOnly cookie so JavaScript cannot steal it.
- JWT_SECRET_KEY is weak and in .env.example as example. Fix: Generate a long random key: python3 -c "import secrets; print(secrets.token_hex(32))"
- No rate limiting. Anyone can brute-force /api/officer/login. Fix: Add Flask-Limiter - 5 login attempts per minute.
- No HTTPS. Fix: Put Nginx + SSL in front, or deploy on Render / Railway with HTTPS.
- OFFICER_CODE fallback is dangerous. Fix: Remove OFFICER_CODE login in production, JWT only.
- SENDER_PASSWORD in .env is Gmail App Password. Fix: Use Gmail App Password, never your real Gmail password.

### 3. AI Engineering - MAKE GEMINI BETTER
- Gemini sometimes returns free text, not structured data. Fix: Force JSON output: {summary, confidence, evidence, missing_info}.
- No RAG. Gemini answers from memory. Fix: Store programme handbook in a vector DB, let Gemini answer only from that handbook.
- No evaluation. We don't know if AI is accurate. Fix: Make 20 test applications, compare AI eligibility vs human officer decision, record accuracy.
- No audit log. If AI makes a mistake, we cannot prove what it said. Fix: Save every AI summary + prompt + response to a new table ai_logs.
- No cost control. Gemini calls can get expensive. Fix: Cache summary per application_id, call Gemini only once.
- Fee blocking is only keyword matching: fee, cost, pay, price. Fix: Use a second classifier prompt to detect fee intent even if user says "how much to join?".

### 4. DevOps / Docker / CI-CD - FOR INTERNSHIP PORTFOLIO
- No GitHub Actions CI. Tests only run on your laptop. Fix: Add .github/workflows/ci.yml - on every push, run pytest, build Docker image, push to Docker Hub.
- No health check. Docker doesn't know if Flask crashed. Fix: Add GET /health returning {"status":"ok"} and add healthcheck in docker-compose.yml.
- Dockerfile is single-stage and big (~500MB). Fix: Multi-stage build - build in one stage, copy only code to slim image (~150MB).
- Gunicorn runs with 1 worker. Fix: Use gunicorn --workers 4 --bind 0.0.0.0:5000 app:app in Dockerfile CMD.
- DEBUG=True in app.py. Fix: DEBUG=False in production, use FLASK_ENV env variable.
- No logs. Fix: Add proper logging to file, not just print(), and add log rotation.
- No backup for Postgres. Fix: Add nightly pg_dump to volume / S3.

### 5. Frontend / UX - MAKE IT LOOK PROFESSIONAL
- No Officer Dashboard. Officers have to type ID manually. Fix: Build dashboard table with all candidates, filter by programme / status / eligibility, search by name/email.
- No Applicant Status Page. Applicant cannot check if they are Enrolled / Waitlisted. Fix: Add "Check My Status" page - enter email + ID.
- Cards are fixed 340px width, not mobile responsive. Fix: Use flex-wrap + media query for phone.
- No form validation. Empty name can be submitted and backend returns error. Fix: Validate in JavaScript before fetch, show red border.
- No loading spinner. When Gemini is thinking, user thinks site froze. Fix: Show "Gemini is thinking..." while waiting.
- Token is lost on refresh confusion. Fix: Show "Logged in as Officer Ada - expires in 1 hour" and Logout button to clear token.
- No error handling for network failure. Fix: Show "Server offline, try again" if fetch fails.

### 6. Testing - MORE TESTS NEEDED
- Only 7 tests now. Missing tests for: GET /api/candidates, GET /api/followup, invalid email, missing full_name, Reject decision, Request Info decision.
- No test for fee variants. Fix: Test "cost", "scholarship", "price", "how much to join?" all escalate to officer.
- No test for capacity across programmes. Fix: Test Data Analytics full does not block Cybersecurity.
- No Docker integration test. Fix: Test that web container can reach db container.
- No frontend test. Fix: Add Playwright test for Apply flow.

### 7. Features To Add Next
- Cohort management page - Officer can create new cohort, set capacity.
- Email templates - Beautiful HTML email instead of plain text.
- CSV export - Officer can download all candidates as CSV for Excel.
- Admin role - Super admin can add / remove officers, not just 2 hardcoded officers.
- Application edit - Applicant can update motivation before officer reviews.
- Notifications - SMS / WhatsApp notification when status changes to Enrolled.

### My Next 3 Steps
1. Fix PostgreSQL + password hashing + JWT HttpOnly cookie
2. Add GitHub Actions CI + /health + multi-stage Dockerfile
3. Build Officer Dashboard + Status Page


---

## Author

Adeniji Michael Oladipupo
GitHub: https://github.com/adeniji471
Docker Hub: https://hub.docker.com/u/michaeladeniji
Focus: DevOps Engineering + AI Engineering

Built for learning + internship portfolio. Human-in-the-loop AI, secure by design.

## License

MIT - free to use for learning.
