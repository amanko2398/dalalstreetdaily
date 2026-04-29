from __future__ import annotations

from datetime import date, datetime

from dalalstreetdaily.models import BrokerageNote, MarketNews, SourceItem

SAMPLE_SOURCE_ITEMS = [
    SourceItem(
        source_name="Moneycontrol Brokerage Recos",
        source_publication="Moneycontrol",
        url="https://www.moneycontrol.com/news/business/stocks/morgan-stanley-rec-overweight-2026-04-28",
        title="Morgan Stanley maintains Overweight on REC after weak quarter",
        fetched_at=datetime(2026, 4, 29, 7, 5),
        published_at=datetime(2026, 4, 28, 18, 10),
        text=(
            "Morgan Stanley maintained Overweight on REC with a target price of Rs 455. "
            "The brokerage said the quarter was weak, with PAT down 21% YoY and 17-22% "
            "below estimates. Higher provisioning and weaker PPOP hurt earnings. NIM came "
            "in at 3.55%, below estimates. AUM growth was muted at 3% YoY and disbursements "
            "fell 9% QoQ. Stage 1 coverage drove elevated provisioning, while underlying "
            "asset quality remained healthy. Valuation is attractive at about 6x FY27 P/E "
            "and 1x P/BV."
        ),
    ),
    SourceItem(
        source_name="CNBC-TV18 Brokerage Radar",
        source_publication="CNBC-TV18",
        url="https://www.cnbctv18.com/market/hdfc-bank-brokerage-radar-2026-04-28",
        title="Brokerage radar: HDFC Bank sees target price upgrades",
        fetched_at=datetime(2026, 4, 29, 7, 7),
        published_at=datetime(2026, 4, 28, 19, 0),
        text=(
            "Morgan Stanley reiterated Overweight on HDFC Bank and raised its target price "
            "to Rs 2150 from Rs 2050. CMP was Rs 1890. The brokerage cited NIM expansion "
            "of 12 bps QoQ, loan growth re-accelerating to 14% YoY and stable asset quality. "
            "PAT was Rs 17621 crore, up 18% YoY and ahead of estimates. Deposit cost "
            "stickiness and fee income are the key risks."
        ),
    ),
    SourceItem(
        source_name="Economic Times Stock Recos",
        source_publication="Economic Times",
        url="https://economictimes.indiatimes.com/markets/stocks/recos/jefferies-initiates-on-kaynes",
        title="Jefferies initiates on Kaynes Technology with Buy",
        fetched_at=datetime(2026, 4, 29, 7, 12),
        published_at=datetime(2026, 4, 28, 20, 30),
        text=(
            "Jefferies initiated coverage on Kaynes Technology with a Buy rating and target "
            "price of Rs 6200, implying 24% upside from CMP of Rs 5000. The brokerage sees "
            "electronics manufacturing growth, a strong order book and margin expansion as "
            "key drivers. Risks include client concentration and execution delays."
        ),
    ),
]


def sample_notes() -> list[BrokerageNote]:
    return [
        BrokerageNote(
            stock_name="HDFC Bank",
            ticker_nse="HDFCBANK",
            ticker_bse="500180",
            sector="Banks - Private",
            sub_sector="Private bank",
            brokerage="Morgan Stanley",
            analyst="Sumeet Kariwala",
            report_date=date(2026, 4, 28),
            rating="Overweight",
            rating_change="Reiterate",
            target_price=2150,
            target_price_change_pct=4.9,
            upside_pct=14,
            cmp=1890,
            estimate_revisions={"FY26 EPS": 3.0, "FY27 EPS": 4.0},
            key_metrics={
                "NIM": "3.62%, up 12 bps QoQ",
                "PAT": "Rs 17,621 crore, up 18% YoY",
                "Loan growth": "14% YoY",
                "GNPA": "1.18%, down 6 bps QoQ",
            },
            thesis_bullets=[
                "NIM expansion of 12 bps QoQ points to improving deposit and loan mix.",
                "Loan growth re-accelerated to 14% YoY after a softer integration phase.",
                "Asset quality remained stable, with GNPA improving 6 bps sequentially.",
                "EPS estimates were lifted 3-4% as operating leverage improves.",
            ],
            risks=["Deposit cost stickiness could cap NIM expansion.", "Fee income may lag peers."],
            catalysts=["Q1FY27 result", "Potential CRR cut"],
            valuation_comment=(
                "At 2.4x FY27 P/BV versus a 5-year average of 2.7x, "
                "risk-reward remains constructive."
            ),
            source_url="https://www.cnbctv18.com/market/hdfc-bank-brokerage-radar-2026-04-28",
            source_publication="CNBC-TV18",
            confidence=0.86,
        ),
        BrokerageNote(
            stock_name="REC",
            ticker_nse="RECLTD",
            ticker_bse="532955",
            sector="NBFCs & HFCs",
            sub_sector="Power finance NBFC",
            brokerage="Morgan Stanley",
            analyst=None,
            report_date=date(2026, 4, 28),
            rating="Overweight",
            rating_change="Reiterate",
            target_price=455,
            target_price_change_pct=None,
            upside_pct=18,
            cmp=386,
            estimate_revisions={"FY26 EPS": -8.0, "FY27 EPS": -5.0},
            key_metrics={
                "PAT": "Down 21% YoY and 17-22% below estimates",
                "NIM": "3.55%, below estimates",
                "AUM growth": "3% YoY",
                "Disbursements": "Down 9% QoQ",
            },
            thesis_bullets=[
                "The quarter missed expectations because provisioning and weaker PPOP "
                "compressed earnings.",
                "AUM growth was muted at 3% YoY as disbursements fell 9% sequentially.",
                "Higher Stage 1 coverage drove elevated credit costs, but underlying "
                "asset quality stayed healthy.",
                "The brokerage still sees valuation support at about 6x FY27 P/E and 1x P/BV.",
            ],
            risks=[
                "Further provisioning could delay earnings recovery.",
                "Power-sector capex approvals may slip.",
            ],
            catalysts=["Normalisation of provisioning", "Renewables and transmission loan growth"],
            valuation_comment="Valuation appears attractive at about 6x FY27 P/E and 1x P/BV.",
            source_url="https://www.moneycontrol.com/news/business/stocks/morgan-stanley-rec-overweight-2026-04-28",
            source_publication="Moneycontrol",
            confidence=0.82,
        ),
        BrokerageNote(
            stock_name="Kaynes Technology",
            ticker_nse="KAYNES",
            ticker_bse=None,
            sector="Capital Goods & Defence",
            sub_sector="Electronics manufacturing services",
            brokerage="Jefferies",
            analyst=None,
            report_date=date(2026, 4, 28),
            rating="Buy",
            rating_change="Initiation",
            target_price=6200,
            target_price_change_pct=None,
            upside_pct=24,
            cmp=5000,
            estimate_revisions={},
            key_metrics={"Upside": "24%", "CMP": "Rs 5,000", "Target price": "Rs 6,200"},
            thesis_bullets=[
                "Jefferies initiated coverage with a Buy rating on a multi-year EMS growth runway.",
                "The order book provides near-term revenue visibility across industrial "
                "and automotive clients.",
                "Operating leverage and richer mix could support margin expansion.",
            ],
            risks=[
                "Client concentration remains a monitorable risk.",
                "Execution delays could defer revenue recognition.",
            ],
            catalysts=["New order wins", "Capacity utilisation improvement"],
            valuation_comment=(
                "Premium multiples are supported by high growth visibility and improving "
                "return ratios."
            ),
            source_url="https://economictimes.indiatimes.com/markets/stocks/recos/jefferies-initiates-on-kaynes",
            source_publication="Economic Times",
            confidence=0.79,
        ),
    ]


def sample_news() -> list[MarketNews]:
    return [
        MarketNews(
            headline="RBI liquidity stance remains supportive ahead of policy",
            summary=(
                "Bond yields stayed range-bound, helping banks' treasury books and "
                "lowering funding anxiety for high-grade NBFCs."
            ),
            affected_tickers=["HDFCBANK", "RECLTD"],
            affected_sectors=["Banks - Private", "NBFCs & HFCs"],
            source_url="https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx",
            source_publication="RBI",
            published_at=datetime(2026, 4, 28, 17, 30),
        )
    ]


def sample_filings() -> list[MarketNews]:
    return [
        MarketNews(
            headline="Tata Motors files JLR wholesale volume update",
            summary=(
                "The filing is worth tracking for read-through to auto OEMs and "
                "ancillaries exposed to premium exports."
            ),
            affected_tickers=["TATAMOTORS"],
            affected_sectors=["Auto - OEM", "Auto Ancillaries"],
            source_url="https://www.bseindia.com/corporates/ann.html",
            source_publication="BSE",
            published_at=datetime(2026, 4, 28, 16, 45),
        )
    ]
