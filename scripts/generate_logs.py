import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic auth logs for U07.")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--accounts", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out-events", type=Path, default=Path("data/events_14d.csv"))
    parser.add_argument("--out-labels", type=Path, default=Path("data/labels_14d.csv"))
    args = parser.parse_args()

    rng = random.Random(args.seed)
    args.out_events.parent.mkdir(parents=True, exist_ok=True)
    args.out_labels.parent.mkdir(parents=True, exist_ok=True)

    users = [f"user_{i:02d}" for i in range(1, args.accounts + 1)]
    countries = ["JO", "DE", "US", "GB", "AE"]
    start = datetime(2026, 12, 1, 8, 0, 0)

    events_rows = []
    labels_rows = []
    event_id = 1

    for day in range(args.days):
        for user in users:
            home_country = countries[int(user[-2:]) % len(countries)]
            base_ip = f"10.0.{int(user[-2:])}.{rng.randint(10, 200)}"
            for _ in range(rng.randint(3, 7)):
                ts = start + timedelta(days=day, hours=rng.randint(0, 15), minutes=rng.randint(0, 59))
                status = "failure" if rng.random() < 0.08 else "success"
                events_rows.append({
                    "event_id": event_id,
                    "timestamp": ts.isoformat(),
                    "user": user,
                    "ip": base_ip,
                    "country": home_country,
                    "status": status,
                })
                labels_rows.append({"event_id": event_id, "is_attack": 0, "scenario": "normal"})
                event_id += 1

        # Brute force
        victim = users[day % len(users)]
        for k in range(8):
            ts = start + timedelta(days=day, hours=2, minutes=k)
            events_rows.append({
                "event_id": event_id,
                "timestamp": ts.isoformat(),
                "user": victim,
                "ip": "198.51.100.10",
                "country": "RU",
                "status": "failure" if k < 7 else "success",
            })
            labels_rows.append({"event_id": event_id, "is_attack": 1, "scenario": "brute_force"})
            event_id += 1

        # Password spraying
        for u in users[:6]:
            ts = start + timedelta(days=day, hours=4, minutes=rng.randint(0, 10))
            events_rows.append({
                "event_id": event_id,
                "timestamp": ts.isoformat(),
                "user": u,
                "ip": "203.0.113.55",
                "country": "CN",
                "status": "failure",
            })
            labels_rows.append({"event_id": event_id, "is_attack": 1, "scenario": "password_spraying"})
            event_id += 1

        # Impossible travel
        u_travel = users[(day * 3) % len(users)]
        t1 = start + timedelta(days=day, hours=10, minutes=0)
        t2 = t1 + timedelta(minutes=12)
        events_rows.append({
            "event_id": event_id,
            "timestamp": t1.isoformat(),
            "user": u_travel,
            "ip": "192.0.2.1",
            "country": "JO",
            "status": "success",
        })
        labels_rows.append({"event_id": event_id, "is_attack": 0, "scenario": "normal"})
        event_id += 1

        events_rows.append({
            "event_id": event_id,
            "timestamp": t2.isoformat(),
            "user": u_travel,
            "ip": "198.51.100.99",
            "country": "US",
            "status": "success",
        })
        labels_rows.append({"event_id": event_id, "is_attack": 1, "scenario": "impossible_travel"})
        event_id += 1

    events_rows.sort(key=lambda r: r["timestamp"])
    label_map = {r["event_id"]: r for r in labels_rows}
    ordered_labels = [label_map[r["event_id"]] for r in events_rows]

    with args.out_events.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["event_id", "timestamp", "user", "ip", "country", "status"])
        writer.writeheader()
        writer.writerows(events_rows)

    with args.out_labels.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["event_id", "is_attack", "scenario"])
        writer.writeheader()
        writer.writerows(ordered_labels)

    print(f"Wrote {len(events_rows)} events to {args.out_events} and labels to {args.out_labels}")


if __name__ == "__main__":
    main()
