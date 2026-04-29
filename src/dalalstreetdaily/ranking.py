from __future__ import annotations

from datetime import date

from dalalstreetdaily.models import BrokerageNote

TIER_1 = {
    "morgan stanley",
    "goldman sachs",
    "jpmorgan",
    "jefferies",
    "macquarie",
    "nomura",
    "bofa",
    "clsa",
    "ubs",
    "hsbc",
    "bernstein",
    "kotak",
    "motilal oswal",
    "mosl",
    "nuvama",
}
TIER_2 = {"hdfc sec", "icici direct", "axis", "jm", "antique", "emkay", "iifl"}
RATING_CHANGE_WEIGHT = {
    "Upgrade": 1.5,
    "Downgrade": 1.5,
    "Initiation": 1.3,
    "Reiterate": 1.0,
    "Unknown": 0.8,
}


def brokerage_weight(name: str) -> float:
    lower = name.lower()
    if any(tier in lower for tier in TIER_1):
        return 1.0
    if any(tier in lower for tier in TIER_2):
        return 0.8
    return 0.6


def liquidity_weight(ticker: str | None) -> float:
    if not ticker:
        return 0.7
    blue_chips = {"HDFCBANK", "RELIANCE", "TCS", "INFY", "ICICIBANK", "SBIN", "RECLTD"}
    return 1.0 if ticker.upper() in blue_chips else 0.75


def recency_decay(report_date: date, run_date: date) -> float:
    age_days = (run_date - report_date).days
    if age_days <= 1:
        return 1.0
    if age_days == 2:
        return 0.7
    if age_days == 3:
        return 0.4
    return 0.0


def sanity_flags(note: BrokerageNote) -> list[str]:
    flags: list[str] = []
    if note.target_price and note.cmp:
        ratio = note.target_price / note.cmp
        if ratio < 0.3 or ratio > 3:
            flags.append("target_price_outside_0.3x_to_3x_cmp")
    if note.confidence < 0.6:
        flags.append("low_confidence")
    return flags


def score_note(note: BrokerageNote, run_date: date) -> BrokerageNote:
    target_delta = abs(note.target_price_change_pct or 0) / 10
    score = (
        brokerage_weight(note.brokerage)
        * liquidity_weight(note.ticker_nse)
        * (1 + target_delta)
        * RATING_CHANGE_WEIGHT[note.rating_change]
        * recency_decay(note.report_date, run_date)
    )
    note.importance_score = round(score, 4)
    note.sanity_flags = sanity_flags(note)
    return note


def rank_notes(notes: list[BrokerageNote], run_date: date) -> list[BrokerageNote]:
    return sorted(
        (score_note(note, run_date) for note in notes),
        key=lambda item: item.importance_score,
        reverse=True,
    )
