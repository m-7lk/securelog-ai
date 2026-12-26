FAIL_THRESHOLD = 3
SPRAY_ACCOUNTS_THRESHOLD = 3


def evaluate_rules(window_features, source_features=None):
    alerts = []

    for row in window_features:
        fails = row["fail_count"]
        successes = row["success_count"]

        if fails >= FAIL_THRESHOLD and successes > 0:
            alerts.append(
                {
                    "account": row["account"],
                    "window_start": row["window_start"],
                    "detector": "rules",
                    "score": float(fails + successes),
                    "observed": {
                        "fail_count": fails,
                        "success_count": successes,
                        "unique_sources": row["unique_sources"],
                        "unique_countries": row["unique_countries"],
                        "off_hours_count": row["off_hours_count"],
                    },
                    "reason": f"R01: {fails} failures followed by {successes} success(es)",
                }
            )
        elif fails >= FAIL_THRESHOLD:
            alerts.append(
                {
                    "account": row["account"],
                    "window_start": row["window_start"],
                    "detector": "rules",
                    "score": float(fails),
                    "observed": {
                        "fail_count": fails,
                        "success_count": successes,
                        "unique_sources": row["unique_sources"],
                        "unique_countries": row["unique_countries"],
                        "off_hours_count": row["off_hours_count"],
                    },
                    "reason": f"R02: {fails} failed login attempts in window",
                }
            )

    if source_features:
        for src in source_features:
            if src["fail_count"] >= FAIL_THRESHOLD and src["unique_accounts"] >= SPRAY_ACCOUNTS_THRESHOLD:
                alerts.append(
                    {
                        "account": "(multiple)",
                        "window_start": src["window_start"],
                        "detector": "rules",
                        "score": float(src["fail_count"] + src["unique_accounts"]),
                        "observed": {
                            "source_ip": src["source_ip"],
                            "fail_count": src["fail_count"],
                            "unique_accounts": src["unique_accounts"],
                            "unique_countries": src["unique_countries"],
                        },
                        "reason": (
                            f"R03: Spraying from {src['source_ip']} across "
                            f"{src['unique_accounts']} accounts ({src['fail_count']} fails)"
                        ),
                    }
                )

    alerts.sort(key=lambda a: a["score"], reverse=True)
    return alerts