from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_and_list_tickets():
    post_response = client.post("/tickets", params={"title": "Drukarka nie działa"})
    assert post_response.status_code == 200
    assert post_response.json()["title"] == "Drukarka nie działa"

    response = client.get("/tickets")
    assert response.status_code == 200
    assert "Drukarka nie działa" in response.json()

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "ticket-api działa"}


