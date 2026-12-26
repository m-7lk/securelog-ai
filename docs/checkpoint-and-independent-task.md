# 05 - Checkpoint and Independent Task

## Checkpoint
- Labels file role: holds the ground-truth scenario and attack flag linked by `event_id` so the detector does not see answers early.
- Explain every field: I can state what each column in the log file and labels file means in simple words.
- Manual window count: I can count events, fails, successes, sources, countries, and off-hours in one window by hand without code.

## Independent Task
- Time and off-hours policy: use `UTC` timestamps and define `off-hours` as before `08:00` or after `18:00` UTC so manual checks and rules are easy and consistent.
- Unusual but normal trip: include a legitimate travel example (for example, flying from `JO` to `AE` with a realistic gap between logins) to test against false alerts.
- Impossible travel note: check ordered location changes with a clear time/distance approximation, and do not treat every country change alone as an attack.