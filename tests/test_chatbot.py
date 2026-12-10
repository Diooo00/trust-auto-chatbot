from app.schemas import (
    ScopeResult,
    GeneratedAnswer
)


def test_chat_business_information(client, monkeypatch):

    def fake_classifier(message, history=None):

        return ScopeResult(
            classification="in_scope",
            intent="business_info",
            search_query="",
            reason="Pertanyaan informasi bisnis."
        )

    def fake_retrieval(question):

        return [
            {
                "id": "services_overview",
                "title": "Layanan Bengkel",
                "content": "Layanan mesin, kaki-kaki, bodywork.",
                "score": 3
            }
        ]

    def fake_generator(message, documents, history=None):

        return GeneratedAnswer(
            answer=(
                "Trust Auto Care menyediakan layanan "
                "mesin, kaki-kaki, dan bodywork."
            ),
            source_ids=["services_overview"],
            needs_human=False
        )

    monkeypatch.setattr(
        "app.main.classify_scope",
        fake_classifier
    )

    monkeypatch.setattr(
        "app.main.retrieve_documents",
        fake_retrieval
    )

    monkeypatch.setattr(
        "app.main.generate_answer",
        fake_generator
    )

    response = client.post(
        "/chat",
        json={
            "message": "Apa saja layanan bengkel?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered"

    assert "mesin" in data["reply"].lower()

    assert "services_overview" in data["source_ids"]


def test_chat_catalog_item(client, monkeypatch):

    def fake_classifier(message, history=None):

        return ScopeResult(
            classification="in_scope",
            intent="catalog_item",
            search_query="filter oli Panther",
            reason="Pencarian sparepart."
        )

    def fake_catalog(
        message,
        search_query,
        item_group,
        history=None
    ):

        assert item_group == "item"

        return {
            "reply": (
                "Filter Oli Panther Euro ditemukan "
                "dalam katalog bengkel."
            ),
            "status": "answered",
            "source_ids": ["6-97309 927"]
        }

    monkeypatch.setattr(
        "app.main.classify_scope",
        fake_classifier
    )

    monkeypatch.setattr(
        "app.main.search_catalog_answer",
        fake_catalog
    )

    response = client.post(
        "/chat",
        json={
            "message": "Apakah tersedia filter oli Panther?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered"

    assert "filter oli panther" in data["reply"].lower()

    assert "6-97309 927" in data["source_ids"]


def test_chat_missing_knowledge(client, monkeypatch):

    def fake_classifier(message, history=None):

        return ScopeResult(
            classification="in_scope",
            intent="business_info",
            search_query="",
            reason="Pertanyaan mengenai informasi bengkel."
        )

    monkeypatch.setattr(
        "app.main.classify_scope",
        fake_classifier
    )

    monkeypatch.setattr(
        "app.main.retrieve_documents",
        lambda question: []
    )

    response = client.post(
        "/chat",
        json={
            "message": "Apa informasi yang belum tersedia?"
        }
    )

    assert response.status_code == 200

    assert response.json()["status"] == "needs_human"