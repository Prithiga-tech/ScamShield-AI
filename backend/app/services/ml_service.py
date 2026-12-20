from __future__ import annotations

import threading
from pathlib import Path

import joblib
import numpy as np

from app.core.config import get_settings
from app.ml.evaluate import load_metrics

_lock = threading.Lock()
_cache: dict = {"loaded": False, "vec": None, "clf": None, "error": None, "names": None}


def reset_cache() -> None:
    with _lock:
        _cache.update({"loaded": False, "vec": None, "clf": None, "error": None, "names": None})


def _load() -> None:
    with _lock:
        if _cache["loaded"]:
            return
        d: Path = get_settings().model_dir
        try:
            vec = joblib.load(d / "vectorizer.joblib")
            clf = joblib.load(d / "model.joblib")
            _cache.update(vec=vec, clf=clf, error=None, names=list(vec.get_feature_names_out()))
        except FileNotFoundError:
            _cache.update(vec=None, clf=None, error="Model files not found. Run: python -m app.ml.train")
        except Exception as exc:  # corrupted / incompatible artifact
            _cache.update(vec=None, clf=None, error=f"Model could not be loaded ({type(exc).__name__}). Retrain the model.")
        _cache["loaded"] = True


def model_status() -> dict:
    _load()
    return {"available": _cache["clf"] is not None, "error": _cache["error"]}


def predict(text: str) -> dict:
    """Returns {available, probability, top_terms, error}. Probability is an UNCALIBRATED model score."""
    _load()
    if _cache["clf"] is None:
        return {"available": False, "probability": None, "top_terms": [], "error": _cache["error"]}
    X = _cache["vec"].transform([text])
    p = float(_cache["clf"].predict_proba(X)[0, 1])
    terms: list[dict] = []
    try:
        contrib = X.multiply(_cache["clf"].coef_[0]).toarray()[0]
        names = _cache["names"]
        for i in np.argsort(contrib)[::-1][:12]:
            if contrib[i] <= 0:
                break
            name = names[i]
            if name.startswith("word__"):
                terms.append({"term": name[6:], "contribution": round(float(contrib[i]), 3)})
            if len(terms) >= 5:
                break
    except Exception:
        terms = []
    return {"available": True, "probability": p, "top_terms": terms, "error": None}


def evaluation_report() -> dict:
    rep = load_metrics(get_settings().model_dir / "metrics.json")
    if not rep or rep.get("status") != "evaluated":
        return {"status": "not_evaluated"}
    return rep
