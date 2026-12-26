from __future__ import annotations

import json
import math
import pickle
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


def _c_factor(n: int) -> float:
    if n <= 1:
        return 0.0
    euler_gamma = 0.5772156649
    return 2.0 * (math.log(n - 1) + euler_gamma) - (2.0 * (n - 1) / n)


def _path_length(row: list[float], node: dict[str, Any], depth: int = 0) -> float:
    if node.get("leaf"):
        return depth + _c_factor(int(node.get("size", 1)))
    if row[int(node["feat"])] < float(node["split"]):
        return _path_length(row, node["left"], depth + 1)
    return _path_length(row, node["right"], depth + 1)


def load_iforest_bundle(model_dir: Path = Path("models/u07_iforest")) -> dict[str, Any] | None:
    meta_path = model_dir / "metadata.json"
    model_path = model_dir / "model.pkl"
    scaler_path = model_dir / "scaler.pkl"
    if not (meta_path.exists() and model_path.exists() and scaler_path.exists()):
        return None

    metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    with model_path.open("rb") as f:
        model_obj = pickle.load(f)
    with scaler_path.open("rb") as f:
        scaler_obj = pickle.load(f)

    return {
        "metadata": metadata,
        "model": model_obj,
        "scaler": scaler_obj,
    }


def score_rows_with_iforest(
    rows: list[dict[str, Any]],
    bundle: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    if not bundle:
        return [{"iforest_score": None, "iforest_flag": 0} for _ in rows]

    meta = bundle["metadata"]
    threshold = float(meta.get("frozen_threshold", 0.65))
    model_obj = bundle["model"]
    scaler = bundle["scaler"]

    trees = model_obj.get("trees", []) if isinstance(model_obj, dict) else []
    sample_size = int(model_obj.get("sample_size", 256)) if isinstance(model_obj, dict) else 256
    cn = _c_factor(sample_size) or 1.0

    means = scaler.get("means", []) if isinstance(scaler, dict) else []
    stds = scaler.get("stds", []) if isinstance(scaler, dict) else []

    user_fail_hist: defaultdict[str, int] = defaultdict(int)
    user_last_country: dict[str, str] = {}
    user_last_ts: dict[str, datetime] = {}
    ip_users: defaultdict[str, set[str]] = defaultdict(set)

    results: list[dict[str, Any]] = []
    for r in rows:
        u = str(r.get("user", ""))
        ip = str(r.get("ip", ""))
        country = str(r.get("country", ""))
        status = str(r.get("status", "")).lower()
        ts_raw = r.get("timestamp")
        ts = ts_raw if isinstance(ts_raw, datetime) else datetime.fromisoformat(str(ts_raw))

        is_fail = 1.0 if status in {"failure", "failed", "fail"} else 0.0
        prev_fails = float(user_fail_hist[u])
        ip_users[ip].add(u)
        distinct_ip_users = float(len(ip_users[ip]))

        country_changed = 1.0 if (u in user_last_country and user_last_country[u] != country) else 0.0
        mins_since_last = (ts - user_last_ts[u]).total_seconds() / 60.0 if u in user_last_ts else 9999.0

        feats = [
            is_fail,
            prev_fails,
            distinct_ip_users,
            country_changed,
            min(mins_since_last, 1440.0),
            float(ts.hour),
        ]

        if means and stds and len(means) == len(feats):
            scaled = [(feats[i] - means[i]) / (stds[i] if stds[i] else 1.0) for i in range(len(feats))]
        else:
            scaled = feats

        if trees:
            avg_h = sum(_path_length(scaled, t) for t in trees) / len(trees)
            score = round(2.0 ** (-avg_h / cn), 6)
        else:
            score = 0.0

        flag = 1 if score >= threshold else 0
        results.append({"iforest_score": score, "iforest_flag": flag})

        user_fail_hist[u] = (user_fail_hist[u] + 1) if is_fail > 0 else 0
        user_last_country[u] = country
        user_last_ts[u] = ts

    return results
