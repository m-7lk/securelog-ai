import argparse
import csv
import json
import math
import pickle
import random
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def load_dataset(events_path: Path, labels_path: Path):
    labels = {}
    with labels_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels[int(row["event_id"])] = int(row["is_attack"])

    rows = []
    with events_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            eid = int(row["event_id"])
            ts = datetime.fromisoformat(row["timestamp"])
            rows.append({
                "event_id": eid,
                "ts": ts,
                "day": (ts.date() - datetime(2026, 12, 1).date()).days + 1,
                "user": row["user"],
                "ip": row["ip"],
                "country": row["country"],
                "status": row["status"],
                "y": labels.get(eid, 0),
            })
    rows.sort(key=lambda r: r["ts"])
    return rows


def build_features(rows):
    user_fail_hist = defaultdict(int)
    user_last_country = {}
    user_last_ts = {}
    ip_users = defaultdict(set)

    X, y, rule_pred, days = [], [], [], []
    for r in rows:
        u = r["user"]
        ts = r["ts"]
        is_fail = 1 if r["status"] == "failure" else 0

        prev_fails = user_fail_hist[u]
        ip_users[r["ip"]].add(u)
        distinct_ip_users = len(ip_users[r["ip"]])

        country_changed = 1 if (u in user_last_country and user_last_country[u] != r["country"]) else 0
        mins_since_last = (ts - user_last_ts[u]).total_seconds() / 60.0 if u in user_last_ts else 9999.0
        impossible_travel_flag = 1 if (country_changed and mins_since_last < 60.0) else 0

        feats = [
            float(is_fail),
            float(prev_fails),
            float(distinct_ip_users),
            float(country_changed),
            float(min(mins_since_last, 1440.0)),
            float(ts.hour),
        ]
        X.append(feats)
        y.append(r["y"])
        days.append(r["day"])

        r_alert = 1 if (
            (is_fail and prev_fails >= 4)
            or (distinct_ip_users >= 4 and is_fail)
            or impossible_travel_flag
        ) else 0
        rule_pred.append(r_alert)

        user_fail_hist[u] = (user_fail_hist[u] + 1) if is_fail else 0
        user_last_country[u] = r["country"]
        user_last_ts[u] = ts

    return X, y, rule_pred, days


def fit_scaler(X_train):
    cols = len(X_train[0])
    means, stds = [], []
    for c in range(cols):
        vals = [row[c] for row in X_train]
        m = sum(vals) / len(vals)
        var = sum((v - m) ** 2 for v in vals) / len(vals)
        s = math.sqrt(var) if var > 1e-12 else 1.0
        means.append(m)
        stds.append(s)
    return {"means": means, "stds": stds}


def transform_scaler(X, scaler):
    means, stds = scaler["means"], scaler["stds"]
    return [[(row[i] - means[i]) / stds[i] for i in range(len(row))] for row in X]


def build_itree(X, depth, max_depth, rng):
    n = len(X)
    if depth >= max_depth or n <= 1:
        return {"leaf": True, "size": n}
    d = len(X[0])
    # pick a feature with variance
    for _ in range(10):
        feat = rng.randrange(d)
        col = [row[feat] for row in X]
        mn, mx = min(col), max(col)
        if mx > mn:
            split = rng.uniform(mn, mx)
            left = [row for row in X if row[feat] < split]
            right = [row for row in X if row[feat] >= split]
            if left and right:
                return {
                    "leaf": False,
                    "feat": feat,
                    "split": split,
                    "left": build_itree(left, depth + 1, max_depth, rng),
                    "right": build_itree(right, depth + 1, max_depth, rng),
                }
    return {"leaf": True, "size": n}


def c_factor(n):
    if n <= 1:
        return 0.0
    euler_gamma = 0.5772156649
    return 2.0 * (math.log(n - 1) + euler_gamma) - (2.0 * (n - 1) / n)


def path_length(row, node, depth=0):
    if node["leaf"]:
        return depth + c_factor(node["size"])
    if row[node["feat"]] < node["split"]:
        return path_length(row, node["left"], depth + 1)
    return path_length(row, node["right"], depth + 1)


def score_rows(X, trees, sample_size):
    cn = c_factor(sample_size) or 1.0
    scores = []
    for row in X:
        avg_h = sum(path_length(row, t) for t in trees) / len(trees)
        scores.append(2.0 ** (-avg_h / cn))
    return scores


def prf(y_true, y_pred):
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return {
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=Path, default=Path("data/events_14d.csv"))
    ap.add_argument("--labels", type=Path, default=Path("data/labels_14d.csv"))
    ap.add_argument("--model-dir", type=Path, default=Path("models/u07_iforest"))
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rows = load_dataset(args.events, args.labels)
    X, y, rule_pred, days = build_features(rows)

    X_train = [r for r, d in zip(X, days) if d <= 7]
    X_val = [r for r, d in zip(X, days) if 8 <= d <= 10]
    y_val = [t for t, d in zip(y, days) if 8 <= d <= 10]
    X_test = [r for r, d in zip(X, days) if d >= 11]
    y_test = [t for t, d in zip(y, days) if d >= 11]
    rule_test = [p for p, d in zip(rule_pred, days) if d >= 11]

    scaler = fit_scaler(X_train)
    Xtr_s = transform_scaler(X_train, scaler)
    Xva_s = transform_scaler(X_val, scaler)
    Xte_s = transform_scaler(X_test, scaler)

    rng = random.Random(args.seed)
    sample_size = min(256, len(Xtr_s))
    max_depth = math.ceil(math.log2(max(2, sample_size)))
    trees = []
    for _ in range(100):
        sub = rng.sample(Xtr_s, sample_size)
        trees.append(build_itree(sub, 0, max_depth, rng))

    val_scores = score_rows(Xva_s, trees, sample_size)
    test_scores = score_rows(Xte_s, trees, sample_size)

    best_thr, best_f1 = 0.5, -1.0
    for q_i in range(75, 99):
        q = q_i / 100.0
        s_sorted = sorted(val_scores)
        thr = s_sorted[int(q * (len(s_sorted) - 1))]
        pred = [1 if s >= thr else 0 for s in val_scores]
        m = prf(y_val, pred)
        if m["f1"] > best_f1:
            best_f1 = m["f1"]
            best_thr = thr

    if_test_pred = [1 if s >= best_thr else 0 for s in test_scores]

    args.model_dir.mkdir(parents=True, exist_ok=True)
    with (args.model_dir / "model.pkl").open("wb") as f:
        pickle.dump({"trees": trees, "sample_size": sample_size, "backend": "pure_python_iforest"}, f)
    with (args.model_dir / "scaler.pkl").open("wb") as f:
        pickle.dump(scaler, f)

    meta = {
        "version": "u07-iforest-v1-fallback",
        "seed": args.seed,
        "feature_names": [
            "is_fail",
            "prev_fails",
            "distinct_ip_users",
            "country_changed",
            "mins_since_last_capped",
            "hour",
        ],
        "split_days": {"train": "1-7", "val": "8-10", "test": "11-14"},
        "frozen_threshold": round(best_thr, 6),
        "validation_f1": round(best_f1, 4),
        "test_rule_metrics": prf(y_test, rule_test),
        "test_iforest_metrics": prf(y_test, if_test_pred),
    }
    (args.model_dir / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
