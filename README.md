# DalalStreetDaily

DalalStreetDaily is a weekday 08:00 IST Indian equity brokerage digest agent. It fetches brokerage summaries, exchange filings and market news, deduplicates them, extracts structured notes, ranks the important calls and writes a mobile-friendly email plus Markdown and JSON archives.

I recommend running it first on a small VPS or Render cron job. That is simpler than Lambda for this workload because brokerage pages often need retries, occasional browser rendering and local archives. Move to AWS Lambda + EventBridge later if you want stricter infra control.

## Quick Setup

```bash
uv sync --extra dev
cp .env.example .env
uv run dsd run --dry
uv run dsd preview
```

Open `http://localhost:8765/digest.html` after preview starts.

The first run uses bundled sample data so you can verify formatting without API keys. To fetch configured sources instead:

```bash
uv run dsd run --dry --live
```

## Streamlit App

If email delivery is more friction than it is worth, run the dashboard instead:

```bash
streamlit run streamlit_app.py
```

The app lists reports by date and gives one-click downloads for PDF, HTML, Markdown and JSON.
It also has a sidebar button to generate today's report.

For Streamlit Community Cloud:

1. Push this repo to GitHub.
2. Create a new Streamlit app.
3. Set the main file to `streamlit_app.py`.
4. Use `requirements.txt` for dependencies.

Streamlit itself is not a scheduler. For automatic daily updates, use one of these:

- A VPS or Mac scheduler running `scripts/run_daily_report.sh` at 08:00.
- GitHub Actions running `dsd run --dry` and committing the new `outputs/YYYY-MM-DD/` files.
- A hosted cron service that hits a private endpoint or runs the command in your deployment.

On this Mac, install the weekday 08:00 report updater with:

```bash
scripts/install_daily_report_macos.sh
```

This updates the report archive without sending email.

## Configuration

- `sources.yaml` controls web, RSS, exchange and regulator sources.
- `watchlist.yaml` can force specific tickers into the digest.
- `ignore.yaml` suppresses noisy brokerages or tickers.
- `.env` holds delivery and model secrets.

For email delivery, Resend is the default because setup is light and reliable for a single daily HTML email. Set `RESEND_API_KEY`, `SENDER_EMAIL` and `RECIPIENT_EMAIL`, then run:

```bash
uv run dsd run
```

## CLI

```bash
dsd run                # full daily run, send email
dsd run --dry          # write files, do not email
dsd run --dry --live   # fetch configured sources, no email
dsd backfill 2026-04-28
dsd preview            # serve latest digest at localhost:8765
dsd sources test       # validate source config
dsd scheduler          # run APScheduler weekday 08:00 IST
```

## Outputs

Each run writes:

- `outputs/YYYY-MM-DD/digest.html`
- `outputs/YYYY-MM-DD/digest.md`
- `outputs/YYYY-MM-DD/digest.pdf`
- `outputs/YYYY-MM-DD/digest.json`
- `outputs/YYYY-MM-DD/rejected.json`
- `outputs/YYYY-MM-DD/raw/`
- `outputs/history.duckdb`

## Architecture

```mermaid
flowchart TD
  A["Scheduler 08:00 IST Mon-Fri"] --> B["Fetcher: httpx, feeds, optional Playwright"]
  B --> C["Raw HTML archive"]
  B --> D["Deduper: canonical URL + content shingles"]
  D --> E["Extractor: LiteLLM to Pydantic JSON"]
  E --> F["Sector Classifier: fixed Indian taxonomy"]
  F --> G["Ranker: broker tier, liquidity, target delta, rating change, recency"]
  G --> H["Renderer: HTML, Markdown, JSON"]
  H --> I["Mailer: Resend or SMTP"]
  G --> J["History DuckDB"]
```

## Quality Guardrails

- Notes below `confidence < 0.6` are rejected.
- Target price sanity checks flag values outside 0.3x to 3x CMP.
- History is persisted in DuckDB for rating-change and target-price comparisons.
- Ranking follows the requested formula using broker tier, liquidity proxy, target-price delta, rating-change weight and recency decay.
- Raw pages are archived for audit.

## Current Implementation Notes

The scaffold is production-shaped but intentionally conservative: dry runs use hand-labelled sample notes, while the live fetch path archives configured pages. The `Extractor` class is the place to wire LiteLLM prompts and provider-specific fallback logic. This keeps setup under ten minutes and avoids pretending credentials or paid sources already exist.

## Testing

```bash
uv run ruff check .
uv run mypy src
uv run pytest
```

The next test additions should be VCR cassettes for each source and golden extraction tests for 20 hand-labelled brokerage notes.

## How I Would Extend This

- WhatsApp delivery via Twilio: render a short TL;DR plus a private link to the full HTML digest.
- Chat interface: expose `outputs/history.duckdb` through Datasette and add a small retrieval layer over prior notes.
- Telegram bot: push top 5 calls at 08:00 IST and support `/stock HDFCBANK` lookups.
- Sector-specific morning call: generate a separate digest filtered by sector and mail it to a focused recipient list.
