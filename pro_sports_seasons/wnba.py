"""WNBA season boundaries — ESPN scoreboard.

WNBA is a single-calendar-year season (May–October). `fetch(2024)` returns
the 2024 season.
"""

from __future__ import annotations

from datetime import date

from ._shared import collect_espn_dates


def fetch(year: int) -> dict[str, date | None]:
    """Fetch WNBA season boundaries via ESPN scoreboard."""
    months = [(year, m) for m in range(5, 11)]  # May–Oct
    return collect_espn_dates("basketball/wnba", months)
