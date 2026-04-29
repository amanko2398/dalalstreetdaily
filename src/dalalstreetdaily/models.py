from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator

from dalalstreetdaily.taxonomy import SECTORS

Rating = Literal[
    "Buy",
    "Overweight",
    "Add",
    "Accumulate",
    "Hold",
    "Neutral",
    "Reduce",
    "Sell",
    "Underweight",
    "Not Rated",
]
RatingChange = Literal["Upgrade", "Downgrade", "Reiterate", "Initiation", "Unknown"]


class BrokerageNote(BaseModel):
    stock_name: str
    ticker_nse: str | None = None
    ticker_bse: str | None = None
    sector: str
    sub_sector: str | None = None
    brokerage: str
    analyst: str | None = None
    report_date: date
    rating: Rating
    rating_change: RatingChange
    target_price: float | None = None
    target_price_change_pct: float | None = None
    upside_pct: float | None = None
    cmp: float | None = None
    estimate_revisions: dict[str, float] = Field(default_factory=dict)
    key_metrics: dict[str, str] = Field(default_factory=dict)
    thesis_bullets: list[str] = Field(default_factory=list, min_length=1)
    risks: list[str] = Field(default_factory=list)
    catalysts: list[str] = Field(default_factory=list)
    valuation_comment: str | None = None
    source_url: HttpUrl
    source_publication: str
    confidence: float = Field(ge=0, le=1)
    importance_score: float = 0
    sanity_flags: list[str] = Field(default_factory=list)

    @field_validator("sector")
    @classmethod
    def sector_must_be_fixed(cls, value: str) -> str:
        if value not in SECTORS:
            raise ValueError(f"sector must be one of fixed taxonomy, got {value}")
        return value


class MarketNews(BaseModel):
    headline: str
    summary: str
    affected_tickers: list[str] = Field(default_factory=list)
    affected_sectors: list[str] = Field(default_factory=list)
    source_url: HttpUrl
    source_publication: str
    published_at: datetime | None = None
    importance_score: float = 0

    @field_validator("affected_sectors")
    @classmethod
    def sectors_must_be_fixed(cls, values: list[str]) -> list[str]:
        invalid = [value for value in values if value not in SECTORS]
        if invalid:
            raise ValueError(f"unknown sectors: {invalid}")
        return values


class SourceItem(BaseModel):
    source_name: str
    source_publication: str
    url: HttpUrl
    title: str
    fetched_at: datetime
    published_at: datetime | None = None
    raw_html_path: str | None = None
    text: str


class Digest(BaseModel):
    run_date: date
    generated_at: datetime
    notes: list[BrokerageNote]
    news: list[MarketNews]
    filings: list[MarketNews]
    tldr: list[str]
    source_count: int
    fetched_count: int
    deduped_count: int
    rejected_count: int
    model_extraction: str
    model_classification: str
    estimated_cost_usd: float
    runtime_seconds: float
