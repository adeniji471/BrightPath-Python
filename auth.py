import os, jwt, datetime
from dotenv import load_dotenv
load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET_KEY", "brightpath-secret-change-me")

OFFICERS = {
    "ada@brightpath.com": {"password": "officer123", "name": "Officer Ada", "id": 1},
    "michael@brightpath.com": {"password": "officer123", "name": "Officer Michael", "id": 2},
}

def create_token(officer):
    payload = {
        "officer_id": officer["id"],
        "name": officer["name"],
        "email": officer["email"],
        "role": "officer",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def verify_token(token):
    try:
        if token.startswith("Bearer "):
            token = token.replace("Bearer ", "")
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except Exception:
        return None

def login_officer(email, password):
    o = OFFICERS.get(email)
    if not o or o["password"] != password:
        return None
    officer = {**o, "email": email}
    return {"token": create_token(officer), "officer": o["name"], "expires_in": "1 hour"}
