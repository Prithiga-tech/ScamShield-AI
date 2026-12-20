from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.case import Case


def save_case(db: Session, result: dict, *, source: str = "text", input_text: str = "") -> Case:
    excerpt = ""
    if get_settings().store_input_excerpt:
        excerpt = (result.get("input") if result["analysis_type"] == "url" else input_text)[:160]
    case = Case(
        analysis_type=result["analysis_type"], source=source, risk_score=result["risk_score"],
        risk_category=result["risk_category"], summary=result["summary"], input_excerpt=excerpt, result=result,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def top_findings(case: Case, n: int = 3) -> list[str]:
    fs = [f for f in case.result.get("findings", []) if f.get("severity") != "info"]
    return [f["title"] for f in fs[:n]]


def list_cases(db: Session, *, q: str | None, analysis_type: str | None, category: str | None,
               limit: int, offset: int) -> tuple[int, list[Case]]:
    stmt = select(Case)
    if analysis_type:
        stmt = stmt.where(Case.analysis_type == analysis_type)
    if category:
        stmt = stmt.where(Case.risk_category == category)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(Case.summary.ilike(like), Case.input_excerpt.ilike(like), cast(Case.result, String).ilike(like)))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.order_by(Case.created_at.desc(), Case.id.desc()).limit(limit).offset(offset)).all()
    return total, list(rows)


def get_case(db: Session, case_id: int) -> Case | None:
    return db.get(Case, case_id)


def dashboard_stats(db: Session) -> dict:
    total = db.scalar(select(func.count(Case.id))) or 0
    suspicious = db.scalar(select(func.count(Case.id)).where(Case.risk_score >= 50)) or 0
    dist_rows = db.execute(select(Case.risk_category, func.count()).group_by(Case.risk_category)).all()
    dist = {c: 0 for c in ("Low indicators", "Moderate", "High", "Critical")}
    dist.update({k: v for k, v in dist_rows})
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=13)
    cutoff = datetime.combine(start, datetime.min.time(), tzinfo=timezone.utc)
    per_day = {(start + timedelta(days=i)).isoformat(): {"total": 0, "suspicious": 0} for i in range(14)}
    for created, score in db.execute(select(Case.created_at, Case.risk_score).where(Case.created_at >= cutoff)).all():
        d = created.date().isoformat()
        if d in per_day:
            per_day[d]["total"] += 1
            if score >= 50:
                per_day[d]["suspicious"] += 1
    recent = db.scalars(select(Case).order_by(Case.created_at.desc(), Case.id.desc()).limit(5)).all()
    return {
        "total_analyses": total, "suspicious_detections": suspicious,
        "risk_distribution": [{"category": k, "count": v} for k, v in dist.items()],
        "activity": [{"date": d, **v} for d, v in per_day.items()],
        "recent": [{"id": c.id, "analysis_type": c.analysis_type, "risk_score": c.risk_score,
                    "risk_category": c.risk_category, "created_at": c.created_at.isoformat(), "summary": c.summary} for c in recent],
    }
