import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import analyze, history
from app.core.config import get_settings
from app.database.session import init_db

log = logging.getLogger("scamshield")
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="ScamShield AI", version="1.0.0", lifespan=lifespan,
              description="Defensive scam and phishing decision-support API. Scores are heuristic risk indicators.")

app.add_middleware(CORSMiddleware, allow_origins=settings.origins, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type"], allow_credentials=False)


@app.middleware("http")
async def limit_request_size(request: Request, call_next):
    cl = request.headers.get("content-length")
    is_upload = request.url.path == "/api/analyze/image"
    cap = settings.max_upload_bytes + 64 * 1024 if is_upload else 64 * 1024
    if cl and cl.isdigit() and int(cl) > cap:
        return JSONResponse({"detail": "Request body is too large."}, status_code=413)
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    # Return field + message only; never echo the submitted content back.
    errs = [{"field": ".".join(str(p) for p in e["loc"] if p != "body"), "message": e["msg"].removeprefix("Value error, ")}
            for e in exc.errors()]
    return JSONResponse({"detail": errs[0]["message"] if errs else "Invalid request.", "errors": errs}, status_code=422)


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    log.error("Unhandled error: %s", type(exc).__name__)
    return JSONResponse({"detail": "Something went wrong on the server."}, status_code=500)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "scamshield-ai", "version": app.version}


app.include_router(analyze.router)
app.include_router(history.router)
