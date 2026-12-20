"""Reproducible training pipeline.  Run from backend/:   python -m app.ml.train

Leakage controls: duplicates removed before splitting; the TF-IDF vectorizer is fitted inside each CV fold and
on the training split only; the held-out test split is used exactly once, after model selection.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from app.ml.evaluate import compute_metrics

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "starter_dataset.csv"
ART = HERE / "artifacts"
SEED = 42


def make_vectorizer() -> FeatureUnion:
    # word n-grams + character n-grams (robust to Tanglish spelling variants)
    return FeatureUnion([
        ("word", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("char", TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)),
    ])


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.strip().lower())


def load_dataset(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8")
    if not {"text", "label"} <= set(df.columns):
        raise ValueError("Dataset needs 'text' and 'label' columns.")
    df = df.dropna(subset=["text", "label"]).copy()
    df["label"] = df["label"].astype(int)
    df["_k"] = df["text"].map(_norm)
    df = df.drop_duplicates(subset="_k").drop(columns="_k")
    if df["label"].nunique() != 2 or df["label"].value_counts().min() < 10:
        raise ValueError("Need at least 10 examples of each class.")
    return df.reset_index(drop=True)


def main(data_path: Path = DATA, test_size: float = 0.25) -> int:
    df = load_dataset(data_path)
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label"], test_size=test_size, stratify=df["label"], random_state=SEED)

    candidates = {
        "logistic_regression": LogisticRegression(max_iter=2000, C=10, class_weight="balanced", random_state=SEED),
        "linear_svm": LinearSVC(C=1.0, class_weight="balanced", random_state=SEED),
    }
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    comparison = {}
    for name, clf in candidates.items():
        pipe = Pipeline([("tfidf", make_vectorizer()), ("clf", clf)])
        res = cross_validate(pipe, X_train, y_train, cv=cv, scoring=["precision", "recall", "f1"])
        comparison[name] = {
            "cv_precision_mean": round(float(res["test_precision"].mean()), 4),
            "cv_recall_mean": round(float(res["test_recall"].mean()), 4),
            "cv_f1_mean": round(float(res["test_f1"].mean()), 4),
            "cv_f1_std": round(float(res["test_f1"].std()), 4),
        }

    # Serving model: logistic regression (gives probability-style outputs). Linear SVM is reported for comparison.
    final = Pipeline([("tfidf", make_vectorizer()), ("clf", candidates["logistic_regression"])])
    final.fit(X_train, y_train)
    pred = final.predict(X_test)
    score = final.predict_proba(X_test)[:, 1]
    test_metrics = compute_metrics(y_test, pred, score, proba=True)

    svm_pipe = Pipeline([("tfidf", make_vectorizer()), ("clf", candidates["linear_svm"])]).fit(X_train, y_train)
    svm_metrics = compute_metrics(y_test, svm_pipe.predict(X_test), svm_pipe.decision_function(X_test), proba=False)

    ART.mkdir(parents=True, exist_ok=True)
    joblib.dump(final.named_steps["tfidf"], ART / "vectorizer.joblib")
    joblib.dump(final.named_steps["clf"], ART / "model.joblib")
    report = {
        "status": "evaluated",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "sklearn_version": sklearn.__version__,
        "dataset": {"path": str(data_path.name), "n_total": int(len(df)), "n_train": int(len(X_train)),
                    "n_test": int(len(X_test)), "class_counts": {str(k): int(v) for k, v in df["label"].value_counts().items()},
                    "provenance": "Small synthetic hand-written starter set; see app/ml/build_starter_dataset.py"},
        "split": {"method": "stratified train_test_split", "test_size": test_size, "random_state": SEED},
        "serving_model": "logistic_regression",
        "cross_validation_on_train": comparison,
        "test_metrics": test_metrics,
        "test_metrics_linear_svm": svm_metrics,
        "calibration": {"validated": False,
                        "note": "Probabilities are NOT calibrated. With a test set this small, calibration cannot be validated. "
                                "Treat model output as a risk indicator."},
        "limitations": [
            "Tiny synthetic dataset: metrics have wide uncertainty and likely overstate real-world performance.",
            "Test set contains the same writing style as training data.",
            "Tamil-English coverage is limited to a few dozen hand-written examples.",
        ],
    }
    (ART / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"cv": comparison, "test": test_metrics}, indent=2))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=DATA)
    ap.add_argument("--test-size", type=float, default=0.25)
    a = ap.parse_args()
    try:
        sys.exit(main(a.data, a.test_size))
    except Exception as exc:  # report, don't leave a half-written artifact claiming success
        print(f"Training failed: {exc}", file=sys.stderr)
        sys.exit(1)
