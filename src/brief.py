import argparse
import sys
from pathlib import Path

from src.parser import parse_logs
from src.per_source import build_source_features
from src.report import write_outputs
from src.rules import evaluate_rules
from src.windows import build_window_features


def _append_iforest_alerts(alerts, win_features, model_dir=Path("models/u07_iforest")):
    try:
        from src.iforest_scorer import load_iforest_bundle, score_rows_with_iforest
    except Exception:
        return alerts

    bundle = load_iforest_bundle(model_dir)
    if not bundle:
        return alerts

    rows = []
    items = win_features.items() if isinstance(win_features, dict) else []
    for key, feat in items:
        if not isinstance(feat, dict):
            continue
        account = feat.get("account") or feat.get("user") or (key[0] if isinstance(key, tuple) and key else str(key))
        ts = feat.get("window_start") or feat.get("timestamp") or feat.get("ts")
        if ts is None:
            continue
        rows.append({
            "account": account,
            "window_start": ts,
            "user": account,
            "timestamp": ts,
            "ip": feat.get("ip", ""),
            "country": feat.get("country", ""),
            "status": "failure" if feat.get("failed_count", 0) > 0 else "success",
        })

    if not rows:
        return alerts

    scored = score_rows_with_iforest(rows, bundle)
    threshold = bundle["metadata"].get("frozen_threshold", 0.65)
    out = list(alerts)
    for row, sc in zip(rows, scored):
        if sc.get("iforest_flag") == 1:
            out.append({
                "window_start": row["window_start"],
                "account": row["account"],
                "detector": "iforest",
                "score": sc.get("iforest_score"),
                "reason": f"Isolation Forest anomaly (>= {threshold})",
            })
    return out


def run_brief(input_path, out_dir):
    src_file = Path(input_path)
    if not src_file.exists() or not src_file.is_file():
        print(f"Error: Input file not found or unreadable: {src_file}", file=sys.stderr)
        return 1

    try:
        valid_rows, errors = parse_logs(src_file)
    except OSError as exc:
        print(f"Error: Unable to read input file: {exc}", file=sys.stderr)
        return 1

    if not valid_rows:
        alerts = []
        write_outputs(alerts, len(errors), out_dir)
        print(f"No valid input rows found. Wrote empty report to {out_dir}")
        return 0

    win_features = build_window_features(valid_rows)
    src_features = build_source_features(valid_rows)
    alerts = evaluate_rules(win_features, src_features)
    alerts = _append_iforest_alerts(alerts, win_features)
    csv_file, html_file = write_outputs(alerts, len(errors), out_dir)

    print(f"Wrote {csv_file} and {html_file} ({len(alerts)} alerts)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run rule-only security brief.")
    parser.add_argument("--input", required=True, help="Path to input CSV log file")
    parser.add_argument("--out", required=True, help="Output directory path")
    args = parser.parse_args(argv)
    return run_brief(args.input, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
