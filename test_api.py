from fastapi.testclient import TestClient
import api

client = TestClient(api.app)


def test_get_practice_set(monkeypatch):
    sample = {
        "course": "MATH 115",
        "questions": [{"question": "What is 2 + 2?", "solution": "4"}]
    }

    monkeypatch.setattr(
        api,
        "load_full_practice_set",
        lambda practice_set_id: sample
    )

    response = client.get("/practice-sets/3")

    assert response.status_code == 200
    assert response.json() == sample


def test_practice_set_not_found(monkeypatch):
    monkeypatch.setattr(
        api,
        "load_full_practice_set",
        lambda practice_set_id: None
    )

    response = client.get("/practice-sets/999")

    assert response.status_code == 404


def test_pdf_too_large(monkeypatch):
    monkeypatch.setattr(api, "MAX_UPLOAD_BYTES", 10)

    response = client.post(
        "/practice-sets/generate",
        data={
            "start_page": "1",
            "end_page": "1",
            "num_questions": "1",
            "difficulty": "easy"
        },
        files={
            "pdf": ("notes.pdf", b"12345678901", "application/pdf")
        }
    )

    assert response.status_code == 413