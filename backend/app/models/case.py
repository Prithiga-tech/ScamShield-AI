from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analysis_type: Mapped[str] = mapped_column(String(16), index=True)  # message | url
    source: Mapped[str] = mapped_column(String(16), default="text")  # text | screenshot
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)
    risk_score: Mapped[float] = mapped_column(Float)
    risk_category: Mapped[str] = mapped_column(String(32), index=True)
    summary: Mapped[str] = mapped_column(Text)
    input_excerpt: Mapped[str] = mapped_column(String(240), default="")
    result: Mapped[dict] = mapped_column(JSON)  # full structured analysis result
