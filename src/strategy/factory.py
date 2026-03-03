"""Strategy factory to instantiate requested strategy by name"""
from typing import Any

from .trend_mode import TrendMode
from .reversion_mode import ReversionMode


def get_strategy(name: str, **kwargs) -> Any:
    n = (name or '').lower()
    if n in ('trend', 'trendmode', 'trend_mode'):
        return TrendMode(**kwargs)
    if n in ('reversion', 'reversionmode', 'reversion_mode'):
        return ReversionMode(**kwargs)
    if n in ('auto', 'automode', 'auto_mode'):
        # Auto mode handled by runner (returns None to indicate auto)
        return 'AUTO'

    raise ValueError(f"Unknown strategy: {name}")
