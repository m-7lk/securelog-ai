import tempfile
import unittest
from pathlib import Path

from src.parser import parse_logs
from src.windows import build_window_features


class TestUnit05(unittest.TestCase):
    def test_duplicate_event_id_reported_and_continues(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_file = Path(tmp_dir) / "logs.csv"
            csv_file.write_text(
                "event_id,timestamp_utc,account,source_ip,country,outcome\n"
                "E1,2026-01-10T10:00:00Z,alice,192.0.2.1,JO,fail\n"
                "E1,2026-01-10T10:02:00Z,alice,192.0.2.1,JO,fail\n"
                "E2,2026-01-10T10:05:00Z,alice,192.0.2.1,JO,success\n",
                encoding="utf-8",
            )

            valid_rows, errors = parse_logs(csv_file)
            self.assertEqual(len(valid_rows), 2)
            self.assertEqual(len(errors), 1)
            self.assertEqual(errors[0]["line"], 3)

    def test_window_boundary_and_unsorted_order(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_file = Path(tmp_dir) / "unsorted.csv"
            csv_file.write_text(
                "event_id,timestamp_utc,account,source_ip,country,outcome\n"
                "E2,2026-01-10T10:10:00Z,alice,192.0.2.1,JO,fail\n"
                "E1,2026-01-10T10:08:00Z,alice,192.0.2.1,JO,fail\n",
                encoding="utf-8",
            )

            valid_rows, errors = parse_logs(csv_file)
            self.assertEqual(errors, [])
            windows = build_window_features(valid_rows)
            self.assertEqual(len(windows), 2)
            self.assertEqual(windows[0]["fail_count"], 1)
            self.assertEqual(windows[1]["fail_count"], 1)


if __name__ == "__main__":
    unittest.main()
    