# securelog-ai

Local authentication-log analyzer built in Python for SOC/analyst review. It turns raw sign-in events into ranked 10-minute review windows, compares a rule-based baseline against an Isolation Forest anomaly detector on held-out dates, and exports safe HTML and CSV alert reports with supporting evidence.

## Core Outcomes (R01–R05)
- **Synthetic Log Generator:** 14 days of normal sign-ins for 50 accounts with injected brute force, password spraying, impossible travel, and success-after-failures scenarios (labels kept separate from detector inputs).
- **Strict Parser:** Validates rows, preserves original files, and reports invalid rows with exact line numbers.
- **Window Feature Builder:** Aggregates per-account and per-source 10-minute windows (failures, successes, distinct IPs/sources, distinct countries, off-hours activity).
- **Baseline vs. ML Comparison:** Rule threshold baseline vs. Isolation Forest evaluated on a frozen unseen time partition.
- **Reports & Exports:** Jinja2 auto-escaped HTML report and spreadsheet-safe CSV ranked alerts.

## Project Phases (U01–U13)
- **U01 — Requirements & Plan:** Defined required outcomes (R01–R05), functional/quality targets, and scope.
- **U02 — Setup & Environment:** Configured Python virtual environment (`.venv`) and core dependencies (`pandas`, `numpy`, `scikit-learn`, `joblib`, `jinja2`, `matplotlib`, `pytest`).
- **U03 — GitHub Workflow:** Structured repository layout, `.gitignore`, issue/branch flow, and small commits.
- **U04 — Log & Experiment Design:** Split event logs and evaluation labels, defined timezone/off-hours policy, and built the 20-event hand-worked fixture.
- **U05 — Parser & Window Features:** Implemented strict parsing, duplicate ID handling, sorting, and 10-minute boundary-safe aggregation.
- **U06 — Rule-Only Baseline:** Built explicit rules, shared alert contract, HTML/CSV outputs, and CLI entry point.
- **U07 — Isolation Forest:** Time-based split (Days 1–7 train, 8–10 validation, 11–14 test), preprocessing fit on train only, threshold selection on validation, and comparison against baseline.
- **U08 — Hardening & Correctness:** Input bounds, XSS/CSV formula neutralization, layered tests, and runtime/memory profiling.
- **U09 — Analyst Handover:** Reproducible fixtures/generator, trusted artifact checks, clean-clone rehearsal, and demo walkthrough.
- **U10 — CI & Automation:** `pytest` suite and GitHub Actions workflow on push/PR.
- **U11 — Local Reproduction:** Runnable CLI workflow (`python -m securelog analyze ...`) and operational notes.
- **U12 — Documentation:** Runbook, traceability matrix, architecture/ADRs, model/dataset cards, and evidence links.
- **U13 — Release & Acceptance:** Verification checks, release tag (`v1.0.0`), and demo readiness.

## Current Recorded Highlights (U07–U10)
- **Temporal Split:** Days 1–7 train, 8–10 validation, 11–14 test.
- **Features:** `is_fail`, `prev_fails`, `distinct_ip_users`, `country_changed`, `mins_since_last_capped`, `hour`.
- **Artifacts & Metric:** `models/u07_iforest/` (`model.pkl`, `scaler.pkl`, `metadata.json`), frozen threshold `0.638574`, test `F1 = 0.9032`.
- **Windows Fallback:** Pure-Python Isolation Forest fallback when DLL/App Control policies restrict `scikit-learn`.
- **Integration & Tests:** `src/iforest_scorer.py`, `_append_iforest_alerts` in `src/brief.py`, and `tests/test_unit08_iforest.py`.

## Quick Start (Local)
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python -m securelog analyze input data/events.csv -out report/
