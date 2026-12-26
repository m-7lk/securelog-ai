from pathlib import Path
from datetime import datetime

from src.iforest_scorer import load_iforest_bundle, score_rows_with_iforest


def test_scorer_handles_missing_bundle(tmp_path: Path):
    rows = [{"user": "u1", "ip": "10.0.0.1", "country": "JO", "status": "success", "timestamp": datetime(2026, 12, 1, 8, 0)}]
    res = score_rows_with_iforest(rows, None)
    assert res == [{"iforest_score": None, "iforest_flag": 0}]


def test_scorer_runs_with_saved_bundle():
    bundle = load_iforest_bundle(Path("models/u07_iforest"))
    assert bundle is not None
    rows = [
        {"user": "user_01", "ip": "10.0.1.5", "country": "JO", "status": "failure", "timestamp": datetime(2026, 12, 1, 2, 0)},
        {"user": "user_01", "ip": "198.51.100.99", "country": "RU", "status": "failure", "timestamp": datetime(2026, 12, 1, 2, 1)},
    ]
    res = score_rows_with_iforest(rows, bundle)
    assert len(res) == 2
    assert all(r["iforest_score"] is not None and r["iforest_flag"] in (0, 1) for r in res)
