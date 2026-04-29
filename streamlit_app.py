from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from dalalstreetdaily.pipeline import run_daily  # noqa: E402

OUTPUTS = ROOT / "outputs"


def report_dirs() -> list[Path]:
    if not OUTPUTS.exists():
        return []
    return sorted(
        [path for path in OUTPUTS.iterdir() if path.is_dir() and (path / "digest.json").exists()],
        reverse=True,
    )


def load_digest(path: Path) -> dict:
    return json.loads((path / "digest.json").read_text(encoding="utf-8"))


def ensure_pdf(path: Path) -> None:
    if (path / "digest.pdf").exists():
        return
    markdown = (path / "digest.md").read_text(encoding="utf-8")
    from dalalstreetdaily.pdf import markdown_to_pdf

    markdown_to_pdf(markdown, path / "digest.pdf")


st.set_page_config(page_title="DalalStreetDaily", page_icon="DSD", layout="wide")

st.markdown(
    """
    <style>
    :root {
      --ink: #17202a;
      --muted: #5d6875;
      --rule: #d9dee7;
      --panel: #f7f8fb;
      --accent: #155e75;
      --accent-2: #0f766e;
    }
    .block-container {
      padding-top: 2rem;
      padding-bottom: 3rem;
      max-width: 1180px;
    }
    h1, h2, h3 {
      letter-spacing: 0;
      color: var(--ink);
    }
    [data-testid="stMetric"] {
      background: #ffffff;
      border: 1px solid var(--rule);
      border-radius: 8px;
      padding: 14px 16px;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    [data-testid="stMetricLabel"] p {
      color: var(--muted);
      font-size: 0.82rem;
    }
    [data-testid="stMetricValue"] {
      color: var(--accent);
      font-weight: 700;
    }
    .dsd-hero {
      border: 1px solid var(--rule);
      border-left: 6px solid var(--accent);
      border-radius: 8px;
      padding: 22px 24px;
      background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
      margin-bottom: 18px;
    }
    .dsd-kicker {
      color: var(--accent-2);
      font-size: 0.78rem;
      text-transform: uppercase;
      font-weight: 700;
      letter-spacing: 0.08em;
      margin-bottom: 6px;
    }
    .dsd-title {
      color: var(--ink);
      font-size: 2.1rem;
      font-weight: 750;
      line-height: 1.1;
      margin-bottom: 8px;
    }
    .dsd-subtitle {
      color: var(--muted);
      font-size: 1rem;
      max-width: 760px;
    }
    .dsd-section-label {
      color: var(--muted);
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-top: 1.2rem;
    }
    .dsd-note {
      border: 1px solid var(--rule);
      border-radius: 8px;
      padding: 16px 18px;
      margin: 12px 0;
      background: #ffffff;
    }
    .dsd-note-title {
      color: var(--ink);
      font-weight: 720;
      font-size: 1.03rem;
    }
    .dsd-note-meta {
      color: var(--muted);
      font-size: 0.86rem;
      margin-bottom: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="dsd-hero">
      <div class="dsd-kicker">Indian Equities Research Brief</div>
      <div class="dsd-title">DalalStreetDaily</div>
      <div class="dsd-subtitle">
        A dated archive of brokerage calls, sector read-throughs and market notes,
        formatted as a concise consulting-style morning report.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Reports")
    dirs = report_dirs()
    labels = [path.name for path in dirs]
    selected_label = st.selectbox("Choose date", labels, index=0 if labels else None)

    st.divider()
    st.caption("Use this while hosted if today's report is missing.")
    if st.button("Generate today's report"):
        import asyncio

        with st.spinner("Generating report..."):
            asyncio.run(run_daily(date.today(), dry=True, sample=True, output_root=OUTPUTS))
        st.success("Report generated.")
        st.rerun()

if not dirs:
    st.info("No reports yet. Generate today's report from the sidebar.")
    st.stop()

selected = OUTPUTS / selected_label
digest = load_digest(selected)
ensure_pdf(selected)

left, right = st.columns([2, 1])
with left:
    st.markdown('<div class="dsd-section-label">Executive Summary</div>', unsafe_allow_html=True)
    st.subheader(f"Report for {selected.name}")
    for bullet in digest.get("tldr", []):
        st.markdown(f"- {bullet}")

with right:
    st.metric("Brokerage notes", len(digest.get("notes", [])))
    st.metric("Sources fetched", digest.get("fetched_count", 0))
    st.metric("After dedupe", digest.get("deduped_count", 0))

pdf_bytes = (selected / "digest.pdf").read_bytes()
html_text = (selected / "digest.html").read_text(encoding="utf-8")
md_text = (selected / "digest.md").read_text(encoding="utf-8")
json_text = (selected / "digest.json").read_text(encoding="utf-8")

download_cols = st.columns(4)
with download_cols[0]:
    st.download_button(
        "Download PDF",
        data=pdf_bytes,
        file_name=f"dalalstreetdaily-{selected.name}.pdf",
        mime="application/pdf",
        width="stretch",
    )
with download_cols[1]:
    st.download_button(
        "Download HTML",
        data=html_text,
        file_name=f"dalalstreetdaily-{selected.name}.html",
        mime="text/html",
        width="stretch",
    )
with download_cols[2]:
    st.download_button(
        "Download Markdown",
        data=md_text,
        file_name=f"dalalstreetdaily-{selected.name}.md",
        mime="text/markdown",
        width="stretch",
    )
with download_cols[3]:
    st.download_button(
        "Download JSON",
        data=json_text,
        file_name=f"dalalstreetdaily-{selected.name}.json",
        mime="application/json",
        width="stretch",
    )

st.divider()

tab_summary, tab_notes, tab_html = st.tabs(["Summary", "Notes", "Rendered HTML"])

with tab_summary:
    st.markdown("### Top Calls")
    rows = []
    for note in digest.get("notes", []):
        rows.append(
            {
                "Stock": note.get("stock_name"),
                "Sector": note.get("sector"),
                "Brokerage": note.get("brokerage"),
                "Rating": note.get("rating"),
                "Change": note.get("rating_change"),
                "TP": note.get("target_price"),
                "Upside %": note.get("upside_pct"),
                "Score": note.get("importance_score"),
            }
        )
    st.dataframe(rows, hide_index=True, width="stretch")

with tab_notes:
    for note in digest.get("notes", []):
        st.markdown('<div class="dsd-note">', unsafe_allow_html=True)
        st.markdown(
            f"<div class='dsd-note-title'>{note['stock_name']} - {note['brokerage']} "
            f"{note['rating']} ({note['rating_change']})</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div class='dsd-note-meta'>{note['sector']} | Source: "
            f"{note['source_publication']}</div>",
            unsafe_allow_html=True,
        )
        for bullet in note.get("thesis_bullets", []):
            st.markdown(f"- {bullet}")
        st.link_button("Open source", note["source_url"])
        st.markdown("</div>", unsafe_allow_html=True)

with tab_html:
    st.html(html_text)
