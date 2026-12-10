"""Load project configuration (assumptions and sourced facts)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"


@lru_cache(maxsize=None)
def load_yaml(name: str) -> dict:
    with (CONFIG_DIR / name).open() as f:
        return yaml.safe_load(f)


def assumptions() -> dict:
    return load_yaml("assumptions.yaml")


def sources() -> dict:
    return load_yaml("sources.yaml")
