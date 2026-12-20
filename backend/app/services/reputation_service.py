"""Optional external reputation check (Google Safe Browsing). OFF unless explicitly configured.

Privacy: when enabled, the analysed URL is sent to Google. Nothing is sent otherwise.
"""
from __future__ import annotations

import httpx

from app.core.config import get_settings

ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"


def reputation_enabled() -> bool:
    s = get_settings()
    return bool(s.enable_external_reputation and s.safe_browsing_api_key)


def check_reputation(url: str) -> dict:
    s = get_settings()
    if not reputation_enabled():
        return {"performed": False, "status": "not_configured",
                "note": "External reputation checking is not configured, so results rely on local heuristics only. "
                        "Set ENABLE_EXTERNAL_REPUTATION=true and SAFE_BROWSING_API_KEY in backend/.env to enable it "
                        "(this sends the URL to Google)."}
    body = {
        "client": {"clientId": "scamshield-ai", "clientVersion": "1.0"},
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
            "platformTypes": ["ANY_PLATFORM"], "threatEntryTypes": ["URL"], "threatEntries": [{"url": url}],
        },
    }
    try:
        r = httpx.post(ENDPOINT, params={"key": s.safe_browsing_api_key}, json=body, timeout=6.0)
        r.raise_for_status()
        matches = r.json().get("matches", [])
    except Exception:
        return {"performed": False, "status": "error",
                "note": "The external reputation service could not be reached. Results rely on local heuristics only."}
    if matches:
        kinds = sorted({m.get("threatType", "UNKNOWN") for m in matches})
        return {"performed": True, "status": "listed", "threat_types": kinds,
                "note": "Google Safe Browsing lists this URL: " + ", ".join(kinds) + "."}
    return {"performed": True, "status": "not_listed",
            "note": "Not listed by Google Safe Browsing. This does not prove the URL is safe; new attacks are often unlisted."}
