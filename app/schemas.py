from typing import Literal
from pydantic import BaseModel, Field, field_validator


class ScopeResult(BaseModel):

    classification: Literal[
        "in_scope",
        "out_of_scope",
        "unclear"
    ]

    intent: Literal[
        "business_info",
        "catalog_item",
        "catalog_service",
        "none"
    ]

    search_query: str = ""

    reason: str



class GeneratedAnswer(BaseModel):
    answer: str

    source_ids: list[str]

    needs_human: bool


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=1500
    )


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=1500
    )

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=10
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value):
        if not value.strip():
            raise ValueError("Pesan tidak boleh kosong.")

        return value.strip()


class ChatResponse(BaseModel):
    reply: str

    status: Literal[
        "answered",
        "out_of_scope",
        "needs_human",
        "unclear"
    ]

    source_ids: list[str] = Field(
        default_factory=list
    )
