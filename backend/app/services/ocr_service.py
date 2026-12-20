"""Safe screenshot handling. Uploaded bytes are validated, decoded in memory and never executed or saved."""
from __future__ import annotations

import io
import shutil

from PIL import Image, UnidentifiedImageError

from app.core.config import get_settings

ALLOWED_FORMATS = {"PNG", "JPEG", "WEBP"}
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".webp"}


class ImageRejected(ValueError):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def _configure_tesseract():
    try:
        import pytesseract
    except ImportError:
        return None
    cmd = get_settings().tesseract_cmd.strip()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
    elif shutil.which("tesseract") is None:
        # common default Windows install path
        import os
        win = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(win):
            pytesseract.pytesseract.tesseract_cmd = win
    return pytesseract


def ocr_status() -> dict:
    pt = _configure_tesseract()
    if pt is None:
        return {"available": False, "reason": "pytesseract is not installed.", "languages": []}
    try:
        pt.get_tesseract_version()
        langs = pt.get_languages(config="")
        return {"available": True, "reason": None, "languages": sorted(langs)}
    except Exception:
        return {"available": False, "reason": "Tesseract OCR engine was not found. Install it or set TESSERACT_CMD.", "languages": []}


def validate_image(filename: str | None, data: bytes) -> Image.Image:
    s = get_settings()
    name = (filename or "").lower()
    if not any(name.endswith(e) for e in ALLOWED_EXT):
        raise ImageRejected("Only PNG, JPG or WEBP screenshots are accepted.", 415)
    if not data:
        raise ImageRejected("The uploaded file is empty.")
    if len(data) > s.max_upload_bytes:
        raise ImageRejected(f"File is larger than {s.max_upload_bytes // (1024 * 1024)} MB.", 413)
    try:
        Image.MAX_IMAGE_PIXELS = s.max_image_pixels
        probe = Image.open(io.BytesIO(data))
        fmt = probe.format
        probe.verify()
        img = Image.open(io.BytesIO(data))
        img.load()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError):
        raise ImageRejected("The file is not a valid image.", 415)
    if fmt not in ALLOWED_FORMATS:
        raise ImageRejected("Image content does not match an allowed type (PNG, JPEG, WEBP).", 415)
    if img.width * img.height > s.max_image_pixels:
        raise ImageRejected("Image dimensions are too large.", 413)
    return img


def extract_text(img: Image.Image) -> dict:
    status = ocr_status()
    if not status["available"]:
        return {"ocr_available": False, "text": "", "language": "", "warning": status["reason"]}
    import pytesseract
    langs = [l for l in ("eng", "tam") if l in status["languages"]] or ["eng"]
    lang = "+".join(langs)
    gray = img.convert("L")
    try:
        text = pytesseract.image_to_string(gray, lang=lang, timeout=25)
    except RuntimeError:
        return {"ocr_available": True, "text": "", "language": lang, "warning": "OCR timed out. Type or paste the text instead."}
    except Exception:
        return {"ocr_available": False, "text": "", "language": lang, "warning": "OCR failed. Type or paste the text instead."}
    text = text.replace("\x00", "").strip()
    warning = None if text else "No text was detected. Try a clearer screenshot or type the text."
    if "tam" not in langs:
        warning = (warning + " " if warning else "") + "Tamil OCR data is not installed, so Tamil script may not be read."
    return {"ocr_available": True, "text": text[: get_settings().max_message_chars], "language": lang, "warning": warning}
