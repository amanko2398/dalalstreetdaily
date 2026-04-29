from __future__ import annotations

import asyncio
from datetime import date

from apscheduler.schedulers.blocking import BlockingScheduler

from dalalstreetdaily.pipeline import run_daily
from dalalstreetdaily.settings import get_settings


def start_scheduler() -> None:
    settings = get_settings()
    scheduler = BlockingScheduler(timezone=settings.timezone)

    @scheduler.scheduled_job("cron", day_of_week="mon-fri", hour=8, minute=0)  # type: ignore[untyped-decorator]
    def weekday_digest() -> None:
        asyncio.run(run_daily(date.today(), dry=False, sample=False))

    scheduler.start()
