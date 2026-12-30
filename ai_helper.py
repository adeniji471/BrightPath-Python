import os
from dotenv import load_dotenv
load_dotenv()

# ---------- RULE-BASED ELIGIBILITY (PDF Rules) ----------
def check_eligibility(programme, qualification, motivation):
    q = (qualification or "").lower()
    m = (motivation or "").lower()
    text = q + " " + m

    has_secondary = any(k in text for k in ["waec","neco","secondary","ond","hnd","bsc","degree","diploma"])

    if not has_secondary:
        return "Not Eligible", "No secondary-school completion stated"

    if programme == "Data Analytics":
        if "spreadsheet" in text or "excel" in text or "sheet" in text:
            return "Eligible", "Secondary + spreadsheet familiarity found"
        return "Needs Human Review", "Spreadsheet familiarity unclear"

    if programme == "Cybersecurity":
        if "computer" in text or "laptop" in text or "it" in text or "tech" in text:
            return "Eligible", "Secondary + basic computer literacy found"
        return "Needs Human Review", "Computer literacy unclear"

    if programme == "AI Automation":
        if "digital" in text or "tool" in text or "ai" in text or "computer" in text:
            return "Eligible", "Secondary + digital-tool familiarity found"
        return "Needs Human Review", "Tool familiarity uncertain / motivation needs clarification"

    return "Needs Human Review", "Programme unclear"

# ---------- GEMINI ----------
def get_summary(applicant, eligibility, reason):
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            prompt = f"Summarise this applicant in 3 sentences for an admissions officer. Do not invent qualifications. Do not decide admission. Applicant: {applicant} Preliminary: {eligibility} Reason: {reason}"
            res = model.generate_content(prompt)
            return {"summary": res.text, "ai_model": "gemini-2.0-flash"}
        except Exception as e:
            print(f"Gemini fallback: {e}")
    return {"summary": f"{applicant.get('full_name')} applied for {applicant.get('programme')}. Preliminary: {eligibility} - {reason}. Motivation: {applicant.get('motivation')}", "ai_model": "rule-based"}

def get_advisory(question, programme):
    q = (question or "").lower()
    # Safety: Never let AI answer fees
    if any(w in q for w in ["fee","payment","cost","scholarship","pay","price"]):
        return "Please contact an officer for fee / payment information. An officer will assist you."
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            prompt = f"You are BrightPath Academy assistant. Programme: {programme}. 12 weeks, remote, 18+. Answer in 2-3 sentences. Never invent fees. Question: {question}"
            return model.generate_content(prompt).text
        except Exception as e:
            print(f"Gemini fallback: {e}")
    # Mock fallback
    if "how long" in q or "duration" in q:
        return f"{programme} is 12 weeks, fully remote."
    if "eligibility" in q or "who can" in q:
        return f"Anyone 18+ with secondary school can apply for {programme}."
    return f"For {programme}: 12-week remote fellowship. Ask an officer for details."

# Keep old names for tests
def mock_ai_summary(applicant):
    return get_summary(applicant, "Eligible", "Test")
def mock_ai_advisory(q, p):
    return get_advisory(q, p)
