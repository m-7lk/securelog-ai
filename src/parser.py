import csv
from datetime import datetime

REQUIRED_COLS = [
    "event_id",
    "timestamp_utc",
    "account",
    "source_ip",
    "country",
    "outcome",
]
VALID_OUTCOMES = ["success", "fail"]


def parse_logs(file_path):
    valid_rows = []
    errors = []
    seen_ids = set()

    with open(file_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []

        for col in REQUIRED_COLS:
            if col not in headers:
                errors.append({"line": 1, "error": f"Missing column: {col}"})
                return valid_rows, errors

        line_num = 2
        for row in reader:
            event_id = row["event_id"].strip()
            ts_text = row["timestamp_utc"].strip()
            account = row["account"].strip()
            source_ip = row["source_ip"].strip()
            country = row["country"].strip()
            outcome = row["outcome"].strip().lower()

            if not event_id:
                errors.append({"line": line_num, "error": "Missing event_id"})
            elif event_id in seen_ids:
                errors.append({"line": line_num, "error": f"Duplicate event_id: {event_id}"})
            elif not account or not source_ip or not country:
                errors.append({"line": line_num, "error": "Missing account, source_ip, or country"})
            elif outcome not in VALID_OUTCOMES:
                errors.append({"line": line_num, "error": f"Bad outcome: {outcome}"})
            else:
                try:
                    dt = datetime.fromisoformat(ts_text.replace("Z", "+00:00"))
                    seen_ids.add(event_id)
                    row["timestamp_utc"] = dt
                    row["outcome"] = outcome
                    valid_rows.append(row)
                except ValueError:
                    errors.append({"line": line_num, "error": f"Bad timestamp: {ts_text}"})

            line_num += 1

    return valid_rows, errors