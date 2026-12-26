WORK_START_HOUR = 8
WORK_END_HOUR = 18


def get_window_start(dt):
    floored_minute = (dt.minute // 10) * 10
    return dt.replace(minute=floored_minute, second=0, microsecond=0)


def is_off_hours(dt):
    return not (WORK_START_HOUR <= dt.hour < WORK_END_HOUR)


def build_window_features(records):
    sorted_records = sorted(records, key=lambda r: r["timestamp_utc"])
    grouped = {}

    for row in sorted_records:
        win_start = get_window_start(row["timestamp_utc"])
        key = (win_start, row["account"])

        if key not in grouped:
            grouped[key] = {
                "window_start": win_start,
                "account": row["account"],
                "fail_count": 0,
                "success_count": 0,
                "sources": set(),
                "countries": set(),
                "off_hours_count": 0,
            }

        item = grouped[key]
        if row["outcome"] == "fail":
            item["fail_count"] += 1
        elif row["outcome"] == "success":
            item["success_count"] += 1

        item["sources"].add(row["source_ip"])
        item["countries"].add(row["country"])
        if is_off_hours(row["timestamp_utc"]):
            item["off_hours_count"] += 1

    features = []
    for item in grouped.values():
        features.append(
            {
                "window_start": item["window_start"],
                "account": item["account"],
                "fail_count": item["fail_count"],
                "success_count": item["success_count"],
                "unique_sources": len(item["sources"]),
                "unique_countries": len(item["countries"]),
                "off_hours_count": item["off_hours_count"],
            }
        )

    return features
