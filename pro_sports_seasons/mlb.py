"""MLB season boundaries — statsapi.mlb.com (no ESPN dependency).

MLB is a single-calendar-year season (Mar–Nov). `fetch(2024)` returns the
2024 season.

statsapi.mlb.com has a clean schedule endpoint that returns gameType per
game, so we don't need ESPN's month-by-month iteration. One call returns
the full season.
"""

from __future__ import annotations

import logging
from datetime import date

from ._http import fetch_json
from ._shared import empty_boundaries

log = logging.getLogger(__name__)

_URL = "https://statsapi.mlb.com/api/v1/schedule"
_REGULAR_TYPE = "R"
# gameType codes: R=Regular, F=Wild Card, D=Division Series, L=LCS, W=World Series
_PLAYOFF_TYPES = {"F", "D", "L", "W"}


def fetch(year: int) -> dict[str, date | None]:
    """Fetch MLB season boundaries from statsapi.mlb.com.

    Returns None for any boundary not yet published (e.g. playoff_end
    before the World Series is scheduled).
    """
    data = fetch_json(
        _URL,
        params={
            "sportId": 1,
            "season": year,
            "gameType": "R,F,D,L,W",
            "fields": "dates,date,games,gameType",
        },
        headers={"User-Agent": "pro-sports-seasons/0.1"},
        timeout=10,
    )
    if not data:
        log.warning("MLB API returned no data for %d", year)
        return empty_boundaries()

    regular_dates: list[date] = []
    playoff_dates: list[date] = []

    for d in data.get("dates", []):
        raw_date = d.get("date")
        if not raw_date:
            continue
        try:
            game_date = date.fromisoformat(raw_date)
        except ValueError:
            continue
        for game in d.get("games", []):
            gt = game.get("gameType", "")
            if gt == _REGULAR_TYPE:
                regular_dates.append(game_date)
            elif gt in _PLAYOFF_TYPES:
                playoff_dates.append(game_date)

    return {
        "regular_season_start": min(regular_dates) if regular_dates else None,
        "regular_season_end": max(regular_dates) if regular_dates else None,
        "playoff_start": min(playoff_dates) if playoff_dates else None,
        "playoff_end": max(playoff_dates) if playoff_dates else None,
    }
