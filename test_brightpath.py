from app import app
import pytest
@pytest.fixture
def client():
    app.config['TESTING']=True
    return app.test_client()
def test_eligible(client):
    r=client.post('/api/apply', json={"full_name":"Ada Test","email":"ada-test1@test.com","programme":"Data Analytics","qualification":"WAEC","motivation":"I know Excel spreadsheet"})
    assert r.status_code==201
    assert r.get_json()["eligibility"]=="Eligible"
def test_needs_review(client):
    r=client.post('/api/apply', json={"full_name":"Bob Test","email":"bob-test1@test.com","programme":"Data Analytics","qualification":"WAEC","motivation":"I want to learn"})
    assert r.get_json()["eligibility"]=="Needs Human Review"
def test_duplicate(client):
    client.post('/api/apply', json={"full_name":"Dup","email":"dup@test.com","programme":"Cybersecurity","qualification":"WAEC","motivation":"computer"})
    r=client.post('/api/apply', json={"full_name":"Dup","email":"dup@test.com","programme":"Cybersecurity","qualification":"WAEC","motivation":"computer"})
    assert r.status_code==409
def test_jwt_login(client):
    r=client.post('/api/officer/login', json={"email":"ada@brightpath.com","password":"officer123"})
    assert r.status_code==200
    assert "token" in r.get_json()
def test_ai_fee_escalation(client):
    r=client.post('/api/ask', json={"question":"What are fees?","programme":"Data Analytics"})
    assert "officer" in r.get_json()["answer"].lower()
def test_review_with_jwt(client):
    login=client.post('/api/officer/login', json={"email":"ada@brightpath.com","password":"officer123"}).get_json()
    token=login["token"]
    app_id=client.post('/api/apply', json={"full_name":"Eve","email":"eve-jwt@test.com","programme":"AI Automation","qualification":"WAEC","motivation":"digital tools"}).get_json()["application_id"]
    r=client.post(f'/api/review/{app_id}', json={"decision":"Approve","reason":"Good"}, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code==200
    assert r.get_json()["status"] in ["Enrolled","Waitlisted"]
def test_capacity_waitlist(client):
    # Cohort capacity is 2, 3rd approve should waitlist
    login=client.post('/api/officer/login', json={"email":"ada@brightpath.com","password":"officer123"}).get_json()
    token=login["token"]
    for i in range(3):
        app_id=client.post('/api/apply', json={"full_name":f"Cap{i}","email":f"cap{i}@test.com","programme":"Cybersecurity","qualification":"WAEC","motivation":"computer"}).get_json()["application_id"]
        r=client.post(f'/api/review/{app_id}', json={"decision":"Approve","reason":"ok"}, headers={"Authorization": f"Bearer {token}"})
    assert r.get_json()["status"]=="Waitlisted"
