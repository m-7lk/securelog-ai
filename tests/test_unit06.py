import tempfile
import unittest
from pathlib import Path

from src.brief import run_brief


class TestUnit06(unittest.TestCase):
    def test_brief_writes_csv_and_html(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            sample_csv = tmp_path / "sample.csv"
            sample_csv.write_text(
                "event_id,timestamp_utc,account,source_ip,country,outcome\n"
                "E1,2026-01-10T10:00:00Z,alice,192.0.2.1,JO,fail\n"
                "E2,2026-01-10T10:02:00Z,alice,192.0.2.1,JO,fail\n"
                "E3,2026-01-10T10:04:00Z,alice,192.0.2.1,JO,fail\n"
                "E4,2026-01-10T10:06:00Z,alice,192.0.2.1,JO,success\n",
                encoding="utf-8",
            )
            out_dir = tmp_path / "out"
            code = run_brief(sample_csv, out_dir)
            self.assertEqual(code, 0)
            self.assertTrue((out_dir / "alerts.csv").exists())
            self.assertTrue((out_dir / "report.html").exists())

    def test_brief_missing_file_returns_error_code(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            code = run_brief(tmp_path / "missing.csv", tmp_path / "out")
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()