# 03 - Hand-Worked Fixture (20 Events)

Window: 10:00 to 10:10 UTC (10 minutes)
Accounts: alice, bob
Test IPs: 192.0.2.10, 192.0.2.20, 192.0.2.30
Countries: JO, US

| event_id | timestamp_utc | account | source_ip | country | outcome |
| --- | --- | --- | --- | --- | --- |
| E01 | 2026-12-09T10:00:10Z | alice | 192.0.2.10 | JO | fail |
| E02 | 2026-12-09T10:00:35Z | alice | 192.0.2.10 | JO | fail |
| E03 | 2026-12-09T10:01:05Z | alice | 192.0.2.10 | JO | fail |
| E04 | 2026-12-09T10:01:40Z | alice | 192.0.2.10 | JO | success |
| E05 | 2026-12-09T10:02:15Z | alice | 192.0.2.10 | JO | success |
| E06 | 2026-12-09T10:02:50Z | alice | 192.0.2.20 | US | fail |
| E07 | 2026-12-09T10:03:20Z | alice | 192.0.2.20 | US | fail |
| E08 | 2026-12-09T10:04:00Z | alice | 192.0.2.20 | US | success |
| E09 | 2026-12-09T10:04:30Z | alice | 192.0.2.10 | JO | success |
| E10 | 2026-12-09T10:05:10Z | alice | 192.0.2.10 | JO | success |
| E11 | 2026-12-09T10:05:45Z | bob | 192.0.2.30 | JO | success |
| E12 | 2026-12-09T10:06:10Z | bob | 192.0.2.30 | JO | success |
| E13 | 2026-12-09T10:06:40Z | bob | 192.0.2.30 | JO | fail |
| E14 | 2026-12-09T10:07:05Z | bob | 192.0.2.30 | JO | success |
| E15 | 2026-12-09T10:07:35Z | bob | 192.0.2.30 | JO | success |
| E16 | 2026-12-09T10:08:00Z | bob | 192.0.2.20 | US | fail |
| E17 | 2026-12-09T10:08:25Z | bob | 192.0.2.20 | US | fail |
| E18 | 2026-12-09T10:08:55Z | bob | 192.0.2.20 | US | fail |
| E19 | 2026-12-09T10:09:20Z | bob | 192.0.2.30 | JO | success |
| E20 | 2026-12-09T10:09:50Z | bob | 192.0.2.30 | JO | success |

## Manual Count (By Hand)
- Total events: 20 (10 for alice, 10 for bob)
- Total fail: 8 (E01, E02, E03, E06, E07, E13, E16, E17, E18 -> actually 9 fails! Let's check carefully: E01, E02, E03 = 3; E06, E07 = 2; E13 = 1; E16, E17, E18 = 3 -> 3 + 2 + 1 + 3 = 9 fails)
- Total success: 11 (20 total minus 9 fails = 11 successes: E04, E05, E08, E09, E10, E11, E12, E14, E15, E19, E20)
- Distinct source_ip values: 3 (192.0.2.10, 192.0.2.20, 192.0.2.30)
- Distinct country values: 2 (JO, US)
- Off-hours attempts (if work hours are 08:00 to 18:00 UTC): 0 (all events are at 10:xx)