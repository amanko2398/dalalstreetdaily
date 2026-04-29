from datetime import date, datetime

from dalalstreetdaily.models import Digest
from dalalstreetdaily.renderer import Renderer, digest_subject
from dalalstreetdaily.sample_data import sample_filings, sample_news, sample_notes


def test_renderer_outputs_required_sections() -> None:
    digest = Digest(
        run_date=date(2026, 4, 29),
        generated_at=datetime(2026, 4, 29, 8, 0),
        notes=sample_notes(),
        news=sample_news(),
        filings=sample_filings(),
        tldr=["One", "Two"],
        source_count=1,
        fetched_count=1,
        deduped_count=1,
        rejected_count=0,
        model_extraction="test",
        model_classification="test",
        estimated_cost_usd=0,
        runtime_seconds=1,
    )
    markdown = Renderer().render_markdown(digest)
    assert "Top 5 Conviction Calls" in markdown
    assert "By Sector" in markdown
    assert "REC" in markdown
    assert digest_subject(digest).startswith("[DalalStreetDaily]")
