# CRT SLA dashboard

A daily-refreshed dashboard of the Customer Relations Team's SLA: the share of escalation (CRT) and social media tickets resolved within 24 business hours. Weekends (Saturday, Sunday) and UAE public holidays don't count. Times are Dubai time.

## How it works

1. Every morning at 08:30 Dubai (04:30 UTC), after the warehouse's 07:00 load, the **Refresh dashboard** workflow runs `scripts/refresh.py`.
2. The script runs `sql/tickets.sql` on BigQuery (`justlifebi.dm.freshdesk_ticket` and `dm.freshchat`, jobs billed to `justlife-apps`) for the last three full months up to today, and writes `site/data/tickets.json`.
3. The workflow packages `site/` (the page and the fresh JSON) and deploys it to GitHub Pages. To stop publishing, set the repository variable `DEPLOY_PAGES` to `false`. The data file is never committed to the repository.

## One-time setup

1. **Service account.** In Google Cloud, create a service account (or ask BI for one) with:
   - `BigQuery Job User` on project `justlife-apps`
   - `BigQuery Data Viewer` on dataset `justlifebi.dm` (or the two tables)
   Create a JSON key for it.
2. **Secret.** In this repository: Settings → Secrets and variables → Actions → New repository secret. Name `GCP_SA_KEY`, value the whole JSON key.
3. **Try it.** Actions → Refresh dashboard → Run workflow. The build job should print `Wrote N rows`.
4. **Publish**: Settings → Pages → Source: GitHub Actions, then run the workflow again. On a free personal account, Pages needs the repository to be public (Settings → General → Change visibility); the data is never committed, so only the code becomes visible.

## Who can see it

The page shows ticket ids, agent names and contact reasons. On a personal GitHub account, a Pages site is public to anyone with the link, even when the repository is private. Access-controlled Pages exist only for organizations on GitHub Enterprise Cloud. To take it down: set `DEPLOY_PAGES` to `false` and unpublish under Settings → Pages.

## Without a service-account key (manual snapshot)

Until a key exists, the page shows the latest snapshot from the `data` branch:

1. In the BigQuery console (project `justlife-apps`), run `sql/console_query.sql`.
2. Save results → CSV (local file).
3. `python scripts/csv_to_json.py results.csv --out tickets.json`, commit `tickets.json` alone to the `data` branch (replace, don't append history), then run the workflow.

Note: with a public repository, the snapshot on the `data` branch is readable by anyone, just like the page itself.

## Changing things

- Holidays, weekend days, CRT groups, months of history: `config.json` (then run `python scripts/make_console_sql.py`). Weekend days use BigQuery's numbering: 1 = Sunday, 7 = Saturday.
- SLA logic: `sql/tickets.sql` (business-hour clock) and `site/index.html` (buckets: CRT 12h / 24h / 24–48h / over 48h; social media 3h / 6h / 12h / 12–24h / over 24h).

## Run locally

```
pip install google-cloud-bigquery
gcloud auth application-default login
python scripts/refresh.py
cd site && python -m http.server
```
