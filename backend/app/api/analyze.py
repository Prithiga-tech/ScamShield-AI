import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.schemas.api import AnalysisResponse, ImageTextResponse, MessageRequest, UrlRequest
from app.services import case_service, ocr_service, reputation_service
from app.services.message_analyzer import analyze_message
from app.services.url_analyzer import UrlValidationError, analyze_url

router = APIRouter(prefix="/api/analyze", tags=["analyze"])
log = logging.getLogger("scamshield")


def _persist(db: Session, result: dict, source: str, text: str) -> tuple[int | None, bool, str | None]:
    try:
        case = case_service.save_case(db, result, source=source, input_text=text)
        return case.id, True, None
    except Exception:
        db.rollback()
        log.exception("Failed to store case")  # no user content logged
        return None, False, "Analysis completed but could not be saved to history."


@router.post("/message", response_model=AnalysisResponse)
def analyze_message_endpoint(req: MessageRequest, db: Session = Depends(get_db)):
    result = analyze_message(req.text)
    result["source"] = req.source
    cid, saved, warn = _persist(db, result, req.source, req.text)
    return AnalysisResponse(case_id=cid, result=result, saved=saved, warning=warn)


@router.post("/url", response_model=AnalysisResponse)
def analyze_url_endpoint(req: UrlRequest, db: Session = Depends(get_db)):
    try:
        result = analyze_url(req.url)
    except UrlValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    result["checks"]["external_reputation"] = reputation_service.check_reputation(result["normalized_url"])
    rep = result["checks"]["external_reputation"]
    if rep.get("status") == "listed":
        result["risk_score"] = max(result["risk_score"], 90.0)
        result["risk_category"] = "Critical"
        result["summary"] = "Listed by an external reputation service. " + result["summary"]
    cid, saved, warn = _persist(db, result, "text", req.url)
    return AnalysisResponse(case_id=cid, result=result, saved=saved, warning=warn)


@router.post("/image", response_model=ImageTextResponse)
async def analyze_image_endpoint(file: UploadFile = File(...)):
    """Validates the screenshot and returns OCR text for the user to review. Nothing is saved or executed."""
    limit = get_settings().max_upload_bytes
    data = bytearray()
    while chunk := await file.read(64 * 1024):
        data.extend(chunk)
        if len(data) > limit:
            raise HTTPException(status_code=413, detail=f"File is larger than {limit // (1024 * 1024)} MB.")
    try:
        img = ocr_service.validate_image(file.filename, bytes(data))
    except ocr_service.ImageRejected as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc))
    return ImageTextResponse(**ocr_service.extract_text(img))
