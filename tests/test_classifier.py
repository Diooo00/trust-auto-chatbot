import json

from app.ai_service import classify_scope
from app.schemas import ScopeResult


def test_classify_business_information(monkeypatch):

    mock_result = {
        "classification": "in_scope",
        "intent": "business_info",
        "search_query": "",
        "reason": "Pertanyaan mengenai lokasi bengkel."
    }

    def fake_generate_json(**kwargs):
        return json.dumps(mock_result)

    monkeypatch.setattr(
        "app.ai_service.generate_json",
        fake_generate_json
    )

    result = classify_scope(
        "Di mana lokasi bengkel?"
    )

    assert isinstance(result, ScopeResult)

    assert result.classification == "in_scope"

    assert result.intent == "business_info"


def test_classify_catalog_item(monkeypatch):

    mock_result = {
        "classification": "in_scope",
        "intent": "catalog_item",
        "search_query": "filter oli Panther",
        "reason": "Pencarian sparepart."
    }

    def fake_generate_json(**kwargs):
        return json.dumps(mock_result)

    monkeypatch.setattr(
        "app.ai_service.generate_json",
        fake_generate_json
    )

    result = classify_scope(
        "Apakah ada filter oli Panther?"
    )

    assert result.classification == "in_scope"

    assert result.intent == "catalog_item"

    assert result.search_query == "filter oli Panther"


def test_classify_catalog_service(monkeypatch):

    mock_result = {
        "classification": "in_scope",
        "intent": "catalog_service",
        "search_query": "bongkar pasang",
        "reason": "Pencarian jasa servis."
    }

    def fake_generate_json(**kwargs):
        return json.dumps(mock_result)

    monkeypatch.setattr(
        "app.ai_service.generate_json",
        fake_generate_json
    )

    result = classify_scope(
        "Apakah ada jasa bongkar pasang?"
    )

    assert result.intent == "catalog_service"

    assert result.search_query == "bongkar pasang"


def test_classify_out_of_scope(monkeypatch):

    mock_result = {
        "classification": "out_of_scope",
        "intent": "none",
        "search_query": "",
        "reason": "Tidak berkaitan dengan usaha bengkel."
    }

    def fake_generate_json(**kwargs):
        return json.dumps(mock_result)

    monkeypatch.setattr(
        "app.ai_service.generate_json",
        fake_generate_json
    )

    result = classify_scope(
        "Bagaimana cara membuat program Python?"
    )

    assert result.classification == "out_of_scope"

    assert result.intent == "none"