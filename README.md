# CRT SLA dashboard

A daily-refreshed dashboard of the Customer Relations Team's SLA: the share of escalation (CRT) and social media tickets resolved within 24 business hours. Weekends (Saturday, Sunday) and UAE public holidays don't count. Times are Dubai time.

## How it works

1. Every morning at 08:30 Dubai (04:30 UTC), after the warehouse's 07:00 load, the **Refresh dashboard** workflow runs `scripts/refresh.py`.
2. The script runs `sql/tickets.sql` on BigQuery (`justlifebi.dm.freshdesk_ticket` and `dm.freshchat`, jobs billed to `justlife-apps`) for the last three full months up to today, and writes `site/data/tickets.json`.
3. The workflow packages `site/` (the page and the fresh JSON). If the repository variable `DEPLOY_PAGES` is `true`, it deploys that to GitHub Pages. The data file is never committed to the repository.

## One-time setup

1. **Service account.** In Google Cloud, create a service account (or ask BI for one) with:
   - `BigQuery Job User` on project `justlife-apps`
   - `BigQuery Data Viewer` on dataset `justlifebi.dm` (or the two tables)
   Create a JSON key for it.
2. **Secret.** In this repository: Settings → Secrets and variables → Actions → New repository secret. Name `GCP_SA_KEY`, value the whole JSON key.
3. **Try it.** Actions → Refresh dashboard → Run workflow. The build job should print `Wrote N rows`.
4. **Publish** (only once you've decided who may see it, see below): Settings → Pages → Source: GitHub Actions. Then Settings → Secrets and variables → Actions → Variables → `DEPLOY_PAGES` = `true`, and run the workflow again.

## Who can see it

The page shows ticket ids, agent names and contact reasons. On a personal GitHub account, a Pages site is public to anyone with the link, even when the repository is private. Access-controlled Pages exist only for organizations on GitHub Enterprise Cloud. Keep `DEPLOY_PAGES` off until the hosting is agreed.

## Changing things

- Holidays, weekend days, CRT groups, months of history: `config.json`. Weekend days use BigQuery's numbering: 1 = Sunday, 7 = Saturday.
- SLA logic: `sql/tickets.sql` (business-hour clock) and `site/index.html` (buckets: CRT 12h / 24h / 24–48h / over 48h; social media 3h / 6h / 12h / 12–24h / over 24h).

## Run locally

```
pip install google-cloud-bigquery
gcloud auth application-default login
python scripts/refresh.py
cd site && python -m http.server
```
