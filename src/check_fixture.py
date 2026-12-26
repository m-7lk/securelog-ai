from datetime import datetime, timezone
from src.per_source import build_source_features
from src.windows import build_window_features

sample_rows = [
    {
        "event_id": "E02",
        "timestamp_utc": datetime(2026, 1, 10, 10, 10, tzinfo=timezone.utc),
        "account": "alice",
        "source_ip": "192.0.2.10",
        "country": "JO",
        "outcome": "fail",
    },
    {
        "event_id": "E01",
        "timestamp_utc": datetime(2026, 1, 10, 10, 5, tzinfo=timezone.utc),
        "account": "alice",
        "source_ip": "192.0.2.10",
        "country": "JO",
        "outcome": "fail",
    },
    {
        "event_id": "E03",
        "timestamp_utc": datetime(2026, 1, 10, 10, 12, tzinfo=timezone.utc),
        "account": "bob",
        "source_ip": "192.0.2.10",
        "country": "AE",
        "outcome": "fail",
    },
]

win_out = build_window_features(sample_rows)
src_out = build_source_features(sample_rows)

print("Window feature row 1:", win_out[0])
print("Per-source feature row 1:", src_out[0])