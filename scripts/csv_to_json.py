"""Turn a BigQuery console CSV export of sql/console_query.sql into site/data/tickets.json.

Usage: python scripts/csv_to_json.py results.csv [--out site/data/tickets.json]
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["id", "src", "s", "g", "a", "c", "ch", "st", "ty", "r", "pr", "t0", "t1", "h", "frt"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", default=str(ROOT / "site" / "data" / "tickets.json"))
    args = ap.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text())

    rows = []
    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            row = [r.get(k) or None for k in FIELDS]
            row[13] = float(row[13]) if row[13] is not None else None
            row[14] = int(float(row[14])) if row[14] is not None else None
            rows.append(row)
    days = sorted(r[11][:10] for r in rows if r[11])
    now = dt.datetime.now(ZoneInfo("Asia/Dubai"))
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "generated_at": now.isoformat(timespec="minutes"),
        "from": days[0] if days else None,
        "to": now.date().isoformat(),
        "weekend_days": cfg["weekend_days"],
        "holidays": cfg["holidays"],
        "fields": FIELDS,
        "rows": rows,
    }, separators=(",", ":")))
    print(f"Wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
