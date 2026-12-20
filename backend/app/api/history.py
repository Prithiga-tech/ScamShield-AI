from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.api import CaseDetail, CaseSummary, HistoryPage
from app.services import case_service, ml_service, ocr_service, report_service, reputation_service

router = APIRouter(tags=["history"])


def _summary(c) -> dict:
    return dict(id=c.id, analysis_type=c.analysis_type, source=c.source, created_at=c.created_at, risk_score=c.risk_score,
                risk_category=c.risk_category, summary=c.summary, input_excerpt=c.input_excerpt,
                top_findings=case_service.top_findings(c))


@router.get("/api/history", response_model=HistoryPage)
def history(q: str | None = Query(None, max_length=100),
            type: Literal["message", "url"] | None = None,
            category: Literal["Low indicators", "Moderate", "High", "Critical"] | None = None,
            limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
            db: Session = Depends(get_db)):
    total, rows = case_service.list_cases(db, q=q, analysis_type=type, category=category, limit=limit, offset=offset)
    return HistoryPage(total=total, limit=limit, offset=offset, items=[CaseSummary(**_summary(c)) for c in rows])


@router.get("/api/history/{case_id}", response_model=CaseDetail)
def history_item(case_id: int, db: Session = Depends(get_db)):
    c = case_service.get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found.")
    return CaseDetail(**_summary(c), result=c.result)


@router.get("/api/metrics")
def metrics(db: Session = Depends(get_db)):
    stats = case_service.dashboard_stats(db)
    stats["model"] = {**ml_service.model_status(), "evaluation": ml_service.evaluation_report()}
    stats["ocr"] = ocr_service.ocr_status()
    stats["external_reputation"] = {"configured": reputation_service.reputation_enabled()}
    return stats


@router.get("/api/reports/{case_id}/pdf")
def report_pdf(case_id: int, db: Session = Depends(get_db)):
    c = case_service.get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found.")
    try:
        pdf = report_service.build_pdf(c)
    except Exception:
        raise HTTPException(status_code=500, detail="The report could not be generated.")
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="scamshield-case-{c.id}.pdf"'})
