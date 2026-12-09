import csv
import html
from pathlib import Path


def write_outputs(alerts, invalid_count, out_dir):
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    csv_file = out_path / "alerts.csv"
    with csv_file.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["window_start", "account", "detector", "score", "reason"])
        for a in alerts:
            writer.writerow(
                [
                    a["window_start"].isoformat(),
                    a["account"],
                    a["detector"],
                    a["score"],
                    a["reason"],
                ]
            )

    rows_html = []
    for a in alerts:
        rows_html.append(
            f"<tr data-account=\"{html.escape(str(a['account']))}\">"
            f"<td>{html.escape(a['window_start'].isoformat())}</td>"
            f"<td>{html.escape(str(a['account']))}</td>"
            f"<td>{html.escape(str(a['detector']))}</td>"
            f"<td>{html.escape(str(a['score']))}</td>"
            f"<td>{html.escape(str(a['reason']))}</td>"
            f"</tr>"
        )

    body_rows = "\n".join(rows_html) if rows_html else "<tr><td colspan='5'>No alerts</td></tr>"
    html_content = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Security Brief Report</title>
</head>
<body>
  <h1>Security Brief</h1>
  <p>Total alerts: {len(alerts)} | Invalid rows rejected: {invalid_count}</p>
  <label for="acct">Filter by account:</label>
  <input id="acct" type="text" placeholder="e.g. alice" oninput="filterRows()" />
  <table border="1" cellpadding="6">
    <thead>
      <tr>
        <th>Window Start</th>
        <th>Account</th>
        <th>Detector</th>
        <th>Score</th>
        <th>Reason</th>
      </tr>
    </thead>
    <tbody id="alert-body">
      {body_rows}
    </tbody>
  </table>
  <script>
    function filterRows() {{
      const q = document.getElementById("acct").value.trim().toLowerCase();
      const rows = document.querySelectorAll("#alert-body tr[data-account]");
      rows.forEach((r) => {{
        const acc = r.getAttribute("data-account").toLowerCase();
        r.style.display = !q || acc.includes(q) ? "" : "none";
      }});
    }}
  </script>
</body>
</html>
"""

    html_file = out_path / "report.html"
    html_file.write_text(html_content, encoding="utf-8")
    return csv_file, html_file
