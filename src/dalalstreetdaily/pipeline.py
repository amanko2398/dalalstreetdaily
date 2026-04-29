from __future__ import annotations

import json
import time
from datetime import date, datetime
from pathlib import Path

from loguru import logger

from dalalstreetdaily.archive import HistoryStore
from dalalstreetdaily.config import load_sources
from dalalstreetdaily.dedupe import dedupe_items
from dalalstreetdaily.extractor import Extractor
from dalalstreetdaily.fetcher import Fetcher
from dalalstreetdaily.mailer import Mailer
from dalalstreetdaily.models import Digest
from dalalstreetdaily.ranking import rank_notes
from dalalstreetdaily.renderer import Renderer, build_tldr, digest_subject
from dalalstreetdaily.sample_data import SAMPLE_SOURCE_ITEMS, sample_filings, sample_news
from dalalstreetdaily.settings import Settings, get_settings


async def run_daily(
    run_date: date,
    dry: bool = False,
    sample: bool = True,
    output_root: Path = Path("outputs"),
    settings: Settings | None = None,
) -> Digest:
    started = time.perf_counter()
    settings = settings or get_settings()
    sources = load_sources()
    raw_dir = output_root / f"{run_date:%Y-%m-%d}" / "raw"

    if sample:
        fetched = SAMPLE_SOURCE_ITEMS
        raw_dir.mkdir(parents=True, exist_ok=True)
        for index, item in enumerate(fetched, start=1):
            path = raw_dir / f"sample-{index}.html"
            path.write_text(
                f"<html><body><h1>{item.title}</h1><p>{item.text}</p></body></html>",
                encoding="utf-8",
            )
            item.raw_html_path = str(path)
    else:
        fetched = await Fetcher(settings=settings, raw_dir=raw_dir).fetch(sources.sources)

    deduped = dedupe_items(fetched)
    extractor = Extractor(dry_run_samples=sample)
    notes, rejected = extractor.extract_notes(deduped, run_date=run_date)
    notes = [note for note in notes if note.confidence >= 0.6]
    notes = rank_notes(notes, run_date)
    news = sample_news() if sample else []
    filings = sample_filings() if sample else []

    digest = Digest(
        run_date=run_date,
        generated_at=datetime.now(),
        notes=notes,
        news=news,
        filings=filings,
        tldr=build_tldr(notes),
        source_count=len([source for source in sources.sources if source.enabled]),
        fetched_count=len(fetched),
        deduped_count=len(deduped),
        rejected_count=len(rejected),
        model_extraction=settings.model_extraction,
        model_classification=settings.model_classification,
        estimated_cost_usd=0.0 if sample else 0.25,
        runtime_seconds=round(time.perf_counter() - started, 2),
    )

    renderer = Renderer()
    md_path, html_path, json_path, pdf_path = renderer.write_outputs(digest, output_root)
    rejected_path = output_root / f"{run_date:%Y-%m-%d}" / "rejected.json"
    rejected_path.write_text(json.dumps(rejected, indent=2), encoding="utf-8")
    HistoryStore(output_root / "history.duckdb").write_notes(notes)

    logger.info("Wrote {}, {}, {}, {}", md_path, html_path, json_path, pdf_path)
    if not dry:
        Mailer(settings).send(
            digest_subject(digest), renderer.render_html(digest), renderer.render_markdown(digest)
        )
    return digest
