"""Query BigQuery for CRT and social media tickets and write site/data/tickets.json.

Auth: Application Default Credentials (in GitHub Actions, set by google-github-actions/auth).
Usage: python scripts/refresh.py [--out site/data/tickets.json]
"""
import argparse
import datetime as dt
import json
import pathlib
from zoneinfo import ZoneInfo

from google.cloud import bigquery

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["id", "src", "s", "g", "a", "c", "ch", "st", "ty", "r", "pr", "t0", "t1", "h", "frt"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site" / "data" / "tickets.json"))
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config.json").read_text())
    sql = (ROOT / "sql" / "tickets.sql").read_text()

    now = dt.datetime.now(ZoneInfo("Asia/Dubai"))
    today = now.date()
    y, m = today.year, today.month - cfg.get("months_back", 3)
    while m < 1:
        m += 12
        y -= 1
    start = dt.date(y, m, 1)

    params = [
        bigquery.ScalarQueryParameter("d0", "DATE", start),
        bigquery.ScalarQueryParameter("d1", "DATE", today),
        bigquery.ArrayQueryParameter("hol", "DATE", [dt.date.fromisoformat(h) for h in cfg["holidays"]]),
        bigquery.ArrayQueryParameter("wk", "INT64", cfg["weekend_days"]),
        bigquery.ArrayQueryParameter("crtg", "INT64", cfg["crt_groups"]),
    ]
    client = bigquery.Client(project=cfg["bq_project"])
    job = client.query(sql, job_config=bigquery.QueryJobConfig(query_parameters=params))
    rows = [[r[f] for f in FIELDS] for r in job.result()]

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "generated_at": now.isoformat(timespec="minutes"),
        "from": start.isoformat(),
        "to": today.isoformat(),
        "weekend_days": cfg["weekend_days"],
        "holidays": cfg["holidays"],
        "fields": FIELDS,
        "rows": rows,
    }, separators=(",", ":")))
    print(f"Wrote {len(rows)} rows ({start} to {today}) to {out}")


if __name__ == "__main__":
    main()
