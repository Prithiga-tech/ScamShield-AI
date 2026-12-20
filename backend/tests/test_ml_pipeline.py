import json

import pandas as pd
import pytest

from app.ml import train
from app.ml.evaluate import compute_metrics


def test_metrics_computation_known_values():
    m = compute_metrics([1, 1, 0, 0], [1, 0, 0, 1], [0.9, 0.4, 0.2, 0.6])
    assert m["confusion_matrix"] == {"tn": 1, "fp": 1, "fn": 1, "tp": 1}
    assert m["false_positive_rate"] == 0.5 and m["precision"] == 0.5 and m["recall"] == 0.5


def test_dataset_loader_removes_duplicates_and_validates(tmp_path):
    rows = [("Hello there %d" % i, 0) for i in range(12)] + [("Scam text %d" % i, 1) for i in range(12)]
    rows += [("hello   THERE 0", 0)]  # normalised duplicate
    p = tmp_path / "d.csv"
    pd.DataFrame(rows, columns=["text", "label"]).to_csv(p, index=False)
    assert len(train.load_dataset(p)) == 24
    pd.DataFrame(rows[:5], columns=["text", "label"]).to_csv(p, index=False)
    with pytest.raises(ValueError):
        train.load_dataset(p)


def test_saved_metrics_file_is_from_real_evaluation():
    if not (train.ART / "metrics.json").exists():
        pytest.skip("Model not trained yet (run python -m app.ml.train).")
    rep = json.loads((train.ART / "metrics.json").read_text(encoding="utf-8"))
    assert rep["status"] == "evaluated"
    assert rep["calibration"]["validated"] is False
    cm = rep["test_metrics"]["confusion_matrix"]
    assert sum(cm.values()) == rep["dataset"]["n_test"]
    assert rep["dataset"]["n_train"] + rep["dataset"]["n_test"] == rep["dataset"]["n_total"]
