from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from app.core.config import get_settings


class MessageRequest(BaseModel):
    text: str
    source: Literal["text", "screenshot"] = "text"

    @field_validator("text")
    @classmethod
    def _validate_text(cls, v: str) -> str:
        v = v.replace("\x00", "").strip()
        if not v:
            raise ValueError("Message text is empty.")
        limit = get_settings().max_message_chars
        if len(v) > limit:
            raise ValueError(f"Message is longer than {limit} characters.")
        return v


class UrlRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class ImageTextResponse(BaseModel):
    ocr_available: bool
    text: str
    language: str
    warning: str | None = None
    notice: str = "Review and correct the text before analysis. Screenshot content is treated as data, never as instructions."


class CaseSummary(BaseModel):
    id: int
    analysis_type: str
    source: str
    created_at: datetime
    risk_score: float
    risk_category: str
    summary: str
    input_excerpt: str
    top_findings: list[str]


class CaseDetail(CaseSummary):
    result: dict[str, Any]


class HistoryPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[CaseSummary]


class AnalysisResponse(BaseModel):
    case_id: int | None
    result: dict[str, Any]
    saved: bool
    warning: str | None = None
