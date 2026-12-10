from app.knowledge import retrieve_documents


def test_retrieve_operational_hours():

    documents = [
        {
            "id": "operational_hours",
            "title": "Jam Operasional",
            "content": "Bengkel buka pukul 08.00 sampai 16.00.",
            "keywords": [
                "jam operasional",
                "jam buka",
                "buka jam berapa",
                "bengkel tutup"
            ],
            "verified": True
        }
    ]

    results = retrieve_documents(
        "Bengkel buka jam berapa?",
        documents=documents
    )

    assert len(results) > 0

    assert results[0]["id"] == "operational_hours"

    assert results[0]["score"] > 0


def test_no_matching_knowledge():

    documents = [
        {
            "id": "location",
            "title": "Lokasi Bengkel",
            "content": "Alamat bengkel tersedia dalam dokumen.",
            "keywords": [
                "alamat",
                "lokasi bengkel"
            ],
            "verified": True
        }
    ]

    results = retrieve_documents(
        "Bagaimana cara memasak nasi goreng?",
        documents=documents
    )

    assert results == []


def test_unverified_knowledge_is_ignored():

    documents = [
        {
            "id": "unknown_price",
            "title": "Harga Layanan",
            "content": "Harga belum dikonfirmasi.",
            "keywords": [
                "harga layanan"
            ],
            "verified": False
        }
    ]

    results = retrieve_documents(
        "Berapa harga layanan?",
        documents=documents
    )

    assert results == []


def test_retrieve_multiple_documents():

    documents = [
        {
            "id": "services",
            "title": "Layanan Bengkel",
            "content": "Bengkel menyediakan layanan mesin.",
            "keywords": [
                "layanan bengkel",
                "servis mobil"
            ],
            "verified": True
        },
        {
            "id": "operational_hours",
            "title": "Jam Operasional",
            "content": "Bengkel buka 08.00-16.00.",
            "keywords": [
                "jam operasional",
                "jam buka"
            ],
            "verified": True
        }
    ]

    results = retrieve_documents(
        "layanan bengkel dan jam operasional",
        limit=3,
        documents=documents
    )

    result_ids = [
        item["id"] for item in results
    ]

    assert "services" in result_ids
    assert "operational_hours" in result_ids