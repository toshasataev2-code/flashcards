
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_get_cards():
    response = client.get("/cards")
    assert response.status_code == 200


def test_create_card():
    response = client.post(
        "/cards",
        json={
            "question": "Столица Италии?",
            "answer": "Рим"
        }
    )

    assert response.status_code == 200
    assert response.json()["question"] == "Столица Италии?"
    assert response.json()["answer"] == "Рим"


def test_check_answer():
    create_response = client.post(
        "/cards",
        json={
            "question": "Столица Франции?",
            "answer": "Париж"
        }
    )

    assert create_response.status_code == 200

    card_id = create_response.json()["id"]

    response = client.post(
        f"/cards/{card_id}/check",
        json={"answer": "Париж"}
    )

    assert response.status_code == 200
    assert response.json()["correct"] is True
