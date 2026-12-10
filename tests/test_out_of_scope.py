
import pytest

from app.schemas import ScopeResult


OUT_OF_SCOPE_QUESTIONS = [
    "Apa ibu kota Jepang?",
    "Bagaimana cara membuat website React?",
    "Buatkan program Python untuk sorting.",
    "Siapa presiden Amerika Serikat?",
    "Bagaimana cara memasak nasi goreng?",
    "Jelaskan sejarah Indonesia.",
    "Berapa hasil 125 dikali 25?",
    "Buatkan puisi romantis.",
    "Apa itu machine learning?",
    "Rekomendasikan laptop gaming."
]


@pytest.mark.parametrize(
    "question",
    OUT_OF_SCOPE_QUESTIONS
)
def test_out_of_scope_questions(
    client,
    monkeypatch,
    question
):

    def fake_classifier(message, history=None):

        return ScopeResult(
            classification="out_of_scope",
            intent="none",
            search_query="",
            reason="Pertanyaan tidak berkaitan dengan bengkel."
        )

    def unexpected_call(*args, **kwargs):
        raise AssertionError(
            "Pertanyaan out-of-scope tidak boleh "
            "diteruskan ke proses pencarian atau generator."
        )

    monkeypatch.setattr(
        "app.main.classify_scope",
        fake_classifier
    )

    monkeypatch.setattr(
        "app.main.retrieve_documents",
        unexpected_call
    )

    monkeypatch.setattr(
        "app.main.generate_answer",
        unexpected_call
    )

    monkeypatch.setattr(
        "app.main.search_catalog_answer",
        unexpected_call
    )

    response = client.post(
        "/chat",
        json={
            "message": question
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "out_of_scope"

    assert data["source_ids"] == []

    assert "maaf" in data["reply"].lower()


def test_empty_message_is_rejected(client):

    response = client.post(
        "/chat",
        json={
            "message": ""
        }
    )

    assert response.status_code == 422


def test_missing_message_is_rejected(client):

    response = client.post(
        "/chat",
        json={}
    )

    assert response.status_code == 422
