from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, HttpUrl


class SourceConfig(BaseModel):
    name: str
    kind: str
    tier: str
    enabled: bool = True
    url: HttpUrl
    robots: str = "respect"


class SourcesConfig(BaseModel):
    sources: list[SourceConfig]
    brokerage_portals: list[str] = []
    foreign_brokers_via_aggregators: list[str] = []


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text()) or {}


def load_sources(path: Path = Path("sources.yaml")) -> SourcesConfig:
    return SourcesConfig.model_validate(load_yaml(path))


def load_ignore(path: Path = Path("ignore.yaml")) -> dict[str, list[str]]:
    data = load_yaml(path)
    return {
        "brokerages": [str(item).lower() for item in data.get("brokerages", [])],
        "tickers": [str(item).upper() for item in data.get("tickers", [])],
    }


def load_watchlist(path: Path = Path("watchlist.yaml")) -> set[str]:
    data = load_yaml(path)
    return {str(item).upper() for item in data.get("tickers", [])}
