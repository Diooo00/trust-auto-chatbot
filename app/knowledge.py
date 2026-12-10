
import json
import re
from pathlib import Path
from functools import lru_cache


# Lokasi file Knowledge Base
PROJECT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_FILE = PROJECT_DIR / "data" / "business_knowledge.json"


def normalize_text(text: str) -> str:
    """
    Mengubah teks menjadi format sederhana
    agar lebih mudah dibandingkan.
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


@lru_cache(maxsize=1)
def load_knowledge():
    """
    Membaca Knowledge Base.
    Hanya mengambil informasi yang sudah diverifikasi.
    """

    with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    documents = data.get("documents", [])

    verified_documents = [
        doc for doc in documents
        if doc.get("verified") is True
        and doc.get("content", "").strip()
        and not doc.get("content", "").strip().startswith("[")
    ]

    return verified_documents



def retrieve_documents(
    question: str,
    limit: int = 3,
    documents=None
):
    """
    Mencari dokumen Knowledge Base berdasarkan keyword.

    documents:
        Jika diberikan, gunakan dokumen tersebut.
        Jika None, gunakan Knowledge Base utama.
    """

    if not isinstance(question, str) or not question.strip():
        return []

    question = normalize_text(question)

    # Menggunakan dokumen custom untuk testing,
    # atau Knowledge Base utama untuk aplikasi.
    source_documents = (
        documents
        if documents is not None
        else load_knowledge()
    )

    results = []

    for document in source_documents:

        if document.get("verified") is False:
            continue

        keywords = document.get("keywords", [])

        matched_keywords = []

        for keyword in keywords:

            keyword = normalize_text(keyword)

            if keyword and keyword in question:
                matched_keywords.append(keyword)

        title = normalize_text(
            document.get("title", "")
        )

        if title and title in question:
            matched_keywords.append(title)

        score = len(set(matched_keywords))

        if score > 0:

            results.append({
                "id": document["id"],
                "title": document["title"],
                "content": document["content"],
                "score": score
            })

    # Mengurutkan dokumen berdasarkan skor tertinggi.
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:limit]