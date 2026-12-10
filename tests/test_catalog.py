import pytest

from app.catalog import search_catalog


def test_search_known_sparepart():

    results = search_catalog(
        "filter oli panther",
        limit=5,
        item_group="item"
    )

    assert len(results) > 0

    assert any(
        "filter oli panther" in item["name"].lower()
        for item in results
    )

    assert all(
        item["item_group"] == "item"
        for item in results
    )


def test_search_by_item_code():

    results = search_catalog(
        "6-97309 927",
        limit=5,
        item_group="item"
    )

    assert len(results) > 0

    assert results[0]["no_item"] == "6-97309 927"


def test_search_service():

    results = search_catalog(
        "bongkar pasang",
        limit=5,
        item_group="service"
    )

    assert len(results) > 0

    assert all(
        item["item_group"] == "service"
        for item in results
    )


def test_search_catalog_no_result():

    results = search_catalog(
        "zzx-no-match-999",
        limit=5,
        item_group="item"
    )

    assert results == []


def test_catalog_does_not_expose_price_by_default(
    monkeypatch
):

    monkeypatch.delenv(
        "CATALOG_SHOW_PRICE",
        raising=False
    )

    results = search_catalog(
        "filter oli panther",
        limit=5,
        item_group="item"
    )

    assert len(results) > 0

    assert all(
        "sale_price" not in item
        for item in results
    )


def test_invalid_item_group():

    with pytest.raises(ValueError):

        search_catalog(
            "filter oli",
            item_group="invalid_group"
        )