
import json

from app.catalog import search_catalog
from app.ai_service import generate_answer


def search_catalog_answer(
    message: str,
    search_query: str,
    item_group: str,
    history=None
):
    """
    Mencari katalog barang atau jasa,
    kemudian menghasilkan jawaban melalui Gemini.
    """

    # 1. Cari data katalog
    results = search_catalog(
        query=search_query or message,
        limit=5,
        item_group=item_group
    )

    # 2. Jika tidak ditemukan
    if not results:
        return {
            "reply": (
                "Maaf, kami belum menemukan item yang "
                "sesuai dalam katalog bengkel. Hal ini "
                "belum memastikan bahwa item tersebut "
                "tidak tersedia. Silakan hubungi admin "
                "Trust Auto Care n Service untuk konfirmasi."
            ),
            "status": "needs_human",
            "source_ids": []
        }

    # 3. Ambil hanya informasi yang aman ditampilkan
    documents = []

    for item in results:

        safe_data = {
            "nama_item": item["name"],
            "kode_item": item["no_item"],
            "kelompok": item["item_group"],
            "satuan": item["unit"],
            "ketersediaan": "Belum diverifikasi"
        }

        # Harga hanya ditambahkan apabila pemilik
        # sudah menyetujui penampilan HargaJual.
        if "sale_price" in item:
            safe_data["harga_jual"] = item["sale_price"]

        documents.append({
            "id": item["no_item"],
            "title": item["name"],
            "content": json.dumps(
                safe_data,
                ensure_ascii=False
            )
        })

    # 4. Generate jawaban
    answer = generate_answer(
        message=message,
        documents=documents,
        history=history
    )

    # 5. Validasi sumber
    allowed_ids = {
        doc["id"] for doc in documents
    }

    if (
        answer.needs_human
        or not answer.answer.strip()
        or not answer.source_ids
        or not set(answer.source_ids).issubset(allowed_ids)
    ):
        return {
            "reply": (
                "Maaf, saya belum dapat memastikan "
                "informasi produk tersebut. Silakan "
                "hubungi admin bengkel untuk konfirmasi."
            ),
            "status": "needs_human",
            "source_ids": []
        }

    return {
        "reply": answer.answer,
        "status": "answered",
        "source_ids": answer.source_ids
    }
