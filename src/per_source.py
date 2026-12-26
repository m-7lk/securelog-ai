from src.windows import get_window_start


def build_source_features(records):
    sorted_records = sorted(records, key=lambda r: r["timestamp_utc"])
    grouped = {}

    for row in sorted_records:
        win_start = get_window_start(row["timestamp_utc"])
        key = (win_start, row["source_ip"])

        if key not in grouped:
            grouped[key] = {
                "window_start": win_start,
                "source_ip": row["source_ip"],
                "fail_count": 0,
                "success_count": 0,
                "accounts": set(),
                "countries": set(),
            }

        item = grouped[key]
        if row["outcome"] == "fail":
            item["fail_count"] += 1
        elif row["outcome"] == "success":
            item["success_count"] += 1

        item["accounts"].add(row["account"])
        item["countries"].add(row["country"])

    source_features = []
    for item in grouped.values():
        source_features.append(
            {
                "window_start": item["window_start"],
                "source_ip": item["source_ip"],
                "fail_count": item["fail_count"],
                "success_count": item["success_count"],
                "unique_accounts": len(item["accounts"]),
                "unique_countries": len(item["countries"]),
            }
        )

    return source_features