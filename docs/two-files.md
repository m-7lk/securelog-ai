# 02 - Two Separate Files

## Why Two Files?
Keep the raw log data separate from the answer/scenario labels so any detector or script does not see the answers in advance, and match rows using `event_id`.

## Log File Fields (Events)
- `event_id`: unique ID for each event
- `timestamp_utc`: time of the event in UTC
- `account`: user account name
- `source_ip`: IP address that made the login attempt
- `country`: country of the source IP
- `outcome`: result of the attempt (for example `success` or `fail`)

## Answer / Scenario File Fields (Labels)
- `event_id`: matching event ID from the log file
- `scenario`: scenario label (for example `normal` or an attack type)
- `is_attack`: simple indicator (`0` or `1`, or `false` or `true`)