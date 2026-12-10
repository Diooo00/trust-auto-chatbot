
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Menentukan direktori utama project
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Memuat API Key asli dari .env project
load_dotenv(PROJECT_DIR / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


def main():

    if not API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY tidak ditemukan."
        )

    print("Menghubungkan ke Gemini...")

    client = genai.Client(
        api_key=API_KEY
    )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="Balas singkat: koneksi Gemini berhasil."
    )

    print("\nHASIL TES GEMINI:")
    print(response.text)


if __name__ == "__main__":
    main()
