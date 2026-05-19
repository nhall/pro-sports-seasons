"""NBA season boundaries — ESPN scoreboard.

NBA seasons span two calendar years (Oct year – Jun year+1). `fetch(2024)`
returns the 2024-25 season (start year = the argument).
"""

from __future__ import annotations

from datetime import date

from ._shared import collect_espn_dates


def fetch(year: int) -> dict[str, date | None]:
    """Fetch NBA season boundaries via ESPN scoreboard.

    NBA seasons span two calendar years; year=2024 returns the 2024-25 season.
    """
    months = (
        [(year, m) for m in range(10, 13)]      # Oct–Dec of season year
        + [(year + 1, m) for m in range(1, 7)]  # Jan–Jun of following year
    )
    return collect_espn_dates("basketball/nba", months)
