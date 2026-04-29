from __future__ import annotations

from datetime import date
from typing import Any

from dalalstreetdaily.models import BrokerageNote, SourceItem
from dalalstreetdaily.sample_data import sample_notes


class Extractor:
    """LLM extraction facade.

    The production path should call LiteLLM here and validate into BrokerageNote.
    The default dry-run path returns bundled hand-labelled examples, which keeps
    setup fast and deterministic before API keys are configured.
    """

    def __init__(self, dry_run_samples: bool = True) -> None:
        self.dry_run_samples = dry_run_samples

    def extract_notes(
        self, items: list[SourceItem], run_date: date
    ) -> tuple[list[BrokerageNote], list[dict[str, Any]]]:
        if self.dry_run_samples:
            notes = [note for note in sample_notes() if (run_date - note.report_date).days <= 3]
            rejected: list[dict[str, Any]] = []
            return notes, rejected
        rejected = [
            {"reason": "llm_extraction_not_configured", "url": str(item.url)} for item in items
        ]
        return [], rejected
