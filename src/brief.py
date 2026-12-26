import argparse
import sys
from pathlib import Path

from src.parser import parse_logs
from src.per_source import build_source_features
from src.report import write_outputs
from src.rules import evaluate_rules
from src.windows import build_window_features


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
