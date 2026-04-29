from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from jinja2 import Environment, PackageLoader, select_autoescape

from dalalstreetdaily.models import BrokerageNote, Digest
from dalalstreetdaily.pdf import markdown_to_pdf


def grouped_by_sector(notes: list[BrokerageNote]) -> dict[str, list[BrokerageNote]]:
    groups: dict[str, list[BrokerageNote]] = defaultdict(list)
    for note in notes:
        groups[note.sector].append(note)
    return dict(groups)


def digest_subject(digest: Digest) -> str:
    sectors = sorted(
        grouped_by_sector(digest.notes).items(), key=lambda item: len(item[1]), reverse=True
    )
    top = ", ".join(sector for sector, _ in sectors[:3]) or "No notes"
    return f"[DalalStreetDaily] {digest.run_date:%d %b %Y} • {len(digest.notes)} notes • {top}"


def build_tldr(notes: list[BrokerageNote]) -> list[str]:
    bullets = []
    if notes:
        top = notes[0]
        target = f"{top.target_price:g}" if top.target_price is not None else "n/a"
        bullets.append(
            f"{top.stock_name} is the top-ranked call: "
            f"{top.brokerage} {top.rating}, TP Rs {target}."
        )
    initiations = [note for note in notes if note.rating_change == "Initiation"]
    if initiations:
        bullets.append(f"{len(initiations)} initiation(s), led by {initiations[0].stock_name}.")
    downgrades = [note for note in notes if note.rating_change == "Downgrade"]
    bullets.append(f"{len(downgrades)} downgrade(s) detected in the filtered note set.")
    sectors = grouped_by_sector(notes)
    if sectors:
        lead_sector = max(sectors.items(), key=lambda item: len(item[1]))[0]
        bullets.append(f"{lead_sector} has the most active brokerage coverage in this run.")
    bullets.append("Read-through is strongest where brokerages changed targets or opened coverage.")
    return [bullet[:150] for bullet in bullets[:5]]


class Renderer:
    def __init__(self) -> None:
        self.env = Environment(
            loader=PackageLoader("dalalstreetdaily", "templates"),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render_markdown(self, digest: Digest) -> str:
        template = self.env.get_template("digest.md.j2")
        return template.render(
            digest=digest, sectors=grouped_by_sector(digest.notes), subject=digest_subject(digest)
        )

    def render_html(self, digest: Digest) -> str:
        template = self.env.get_template("digest.html.j2")
        return template.render(
            digest=digest, sectors=grouped_by_sector(digest.notes), subject=digest_subject(digest)
        )

    def write_outputs(self, digest: Digest, output_root: Path) -> tuple[Path, Path, Path, Path]:
        output_dir = output_root / f"{digest.run_date:%Y-%m-%d}"
        output_dir.mkdir(parents=True, exist_ok=True)
        md_path = output_dir / "digest.md"
        html_path = output_dir / "digest.html"
        json_path = output_dir / "digest.json"
        pdf_path = output_dir / "digest.pdf"
        markdown = self.render_markdown(digest)
        md_path.write_text(markdown, encoding="utf-8")
        html_path.write_text(self.render_html(digest), encoding="utf-8")
        json_path.write_text(json.dumps(digest.model_dump(mode="json"), indent=2), encoding="utf-8")
        markdown_to_pdf(markdown, pdf_path)
        return md_path, html_path, json_path, pdf_path


def previous_trading_day(run_date: date) -> date:
    days_back = 3 if run_date.weekday() == 0 else 1
    return date.fromordinal(run_date.toordinal() - days_back)
