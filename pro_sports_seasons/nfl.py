"""NFL season boundaries — ESPN scoreboard.

NFL seasons span two calendar years (Sep year – Feb year+1). `fetch(2024)`
returns the 2024-25 season (start year = the argument).
"""

from __future__ import annotations

from datetime import date

from ._shared import collect_espn_dates


def fetch(year: int) -> dict[str, date | None]:
    """Fetch NFL season boundaries via ESPN scoreboard.

    NFL season.type 2=regular, 3=playoffs (Wild Card through Super Bowl).
    """
    months = (
        [(year, m) for m in range(9, 13)]       # Sep–Dec of season year
        + [(year + 1, m) for m in range(1, 3)]  # Jan–Feb of following year
    )
    return collect_espn_dates("football/nfl", months)
