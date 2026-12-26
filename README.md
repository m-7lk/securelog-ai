
## Isolation Forest Anomaly Detection (U07–U10)

- **Temporal split:** Days 1–7 train, 8–10 validation, 11–14 test.
- **Features:** `is_fail`, `prev_fails`, `distinct_ip_users`, `country_changed`, `mins_since_last_capped`, `hour`.
- **Artifacts:** `models/u07_iforest/` (`model.pkl`, `scaler.pkl`, `metadata.json`), frozen threshold `0.638574`, test F1 `0.9032`.
- **Windows fallback:** Pure-Python Isolation Forest implementation when DLL/App Control restrictions block `scikit-learn`.
- **Integration & tests:** `src/iforest_scorer.py`, `_append_iforest_alerts` in `src/brief.py`, and `tests/test_unit08_iforest.py`.
