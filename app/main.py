
import os
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import ChatRequest, ChatResponse
from app.knowledge import retrieve_documents
from app.ai_service import classify_scope, generate_answer
from app.catalog_service import search_catalog_answer


# Logging
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Trust Auto Care AI Chatbot",

    description=(
        "AI Customer Service Chatbot "
        "Trust Auto Care n Service"
    ),

    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

origins = [
    origin.strip()

    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:3000,http://localhost:5173"
    ).split(",")

    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,

    allow_origins=origins,

    allow_credentials=False,

    allow_methods=["GET", "POST"],

    allow_headers=["Content-Type"]
)


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "Trust Auto Care Chatbot"
    }


# ==========================================
# CHAT ENDPOINT
# ==========================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    message = request.message

    history = request.history

    try:

        # STEP 1: CLASSIFY QUESTION

        classification = classify_scope(
            message,
            history
        )

        # STEP 2: OUT OF SCOPE

        if classification.classification == "out_of_scope":

            return ChatResponse(

                reply=(
                    "Maaf, saya merupakan asisten virtual "
                    "Trust Auto Care n Service yang khusus "
                    "membantu memberikan informasi mengenai "
                    "layanan dan pelayanan bengkel. "
                    "Saya belum dapat membantu pertanyaan "
                    "di luar ruang lingkup tersebut."
                ),

                status="out_of_scope",

                source_ids=[]
            )

        # STEP 3: UNCLEAR QUESTION

        if classification.classification == "unclear":

            return ChatResponse(

                reply=(
                    "Maaf, boleh dijelaskan kembali "
                    "pertanyaan Anda? Saya siap membantu "
                    "memberikan informasi mengenai "
                    "Trust Auto Care n Service."
                ),

                status="unclear",

                source_ids=[]
            )

        # ==========================================
        # CATALOG ROUTING
        # ==========================================

        if classification.intent in [
            "catalog_item",
            "catalog_service"
        ]:

            item_group = (
                "item"
                if classification.intent == "catalog_item"
                else "service"
            )

            catalog_result = search_catalog_answer(
                message=message,
                search_query=classification.search_query,
                item_group=item_group,
                history=history
            )

            return ChatResponse(
                reply=catalog_result["reply"],
                status=catalog_result["status"],
                source_ids=catalog_result["source_ids"]
            )

        # STEP 4: KNOWLEDGE RETRIEVAL

        retrieval_query = " ".join(
            [
                item.content
                for item in history[-4:]
                if item.role == "user"
            ] + [message]
        )

        documents = retrieve_documents(
            retrieval_query
        )

        # STEP 5: KNOWLEDGE NOT FOUND

        if not documents:

            return ChatResponse(

                reply=(
                    "Maaf, informasi yang Anda tanyakan "
                    "belum tersedia dalam basis pengetahuan "
                    "kami. Silakan hubungi pihak "
                    "Trust Auto Care n Service untuk "
                    "mendapatkan konfirmasi lebih lanjut."
                ),

                status="needs_human",

                source_ids=[]
            )

        # STEP 6: GENERATE ANSWER

        result = generate_answer(
            message,
            documents,
            history
        )

        # STEP 7: VALIDATE SOURCE REFERENCES

        allowed_ids = {
            document["id"]
            for document in documents
        }

        result_ids = set(result.source_ids)

        if (
            result.needs_human
            or not result.answer.strip()
            or not result_ids
            or not result_ids.issubset(allowed_ids)
        ):

            return ChatResponse(

                reply=(
                    "Maaf, saya belum memiliki "
                    "informasi yang cukup untuk menjawab "
                    "pertanyaan tersebut secara akurat. "
                    "Silakan hubungi pihak bengkel "
                    "untuk mendapatkan informasi lebih lanjut."
                ),

                status="needs_human",

                source_ids=[]
            )

        # STEP 8: RETURN ANSWER

        return ChatResponse(

            reply=result.answer,

            status="answered",

            source_ids=result.source_ids
        )

    except Exception as error:

        logger.exception(
            "Chatbot processing failed: %s",
            error
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "Layanan chatbot sedang mengalami "
                "gangguan. Silakan coba kembali."
            )
        )
