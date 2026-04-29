from __future__ import annotations

from pathlib import Path

import duckdb

from dalalstreetdaily.models import BrokerageNote


class HistoryStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> duckdb.DuckDBPyConnection:
        return duckdb.connect(str(self.path))

    def _init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                create table if not exists notes_history (
                    brokerage varchar,
                    ticker varchar,
                    report_date date,
                    rating varchar,
                    target_price double,
                    source_url varchar,
                    primary key (brokerage, ticker, report_date, source_url)
                )
                """
            )

    def write_notes(self, notes: list[BrokerageNote]) -> None:
        with self._connect() as conn:
            for note in notes:
                ticker = note.ticker_nse or note.ticker_bse or note.stock_name
                conn.execute(
                    """
                    insert or replace into notes_history
                    values (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        note.brokerage,
                        ticker,
                        note.report_date,
                        note.rating,
                        note.target_price,
                        str(note.source_url),
                    ],
                )
