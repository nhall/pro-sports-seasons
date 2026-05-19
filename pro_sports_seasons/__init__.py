"""pro-sports-seasons — regular-season and playoff date ranges for the five major US pro leagues.

Quick start:

    >>> from pro_sports_seasons import fetch
    >>> fetch("NHL", 2024)
    {'regular_season_start': datetime.date(2024, 10, 4),
     'regular_season_end':   datetime.date(2025, 4, 18),
     'playoff_start':        datetime.date(2025, 4, 19),
     'playoff_end':          datetime.date(2025, 6, 18)}

Per-league access if you prefer explicit imports:

    >>> from pro_sports_seasons import mlb, nba, nhl, nfl, wnba
    >>> mlb.fetch(2024)

Season-year semantics (the one thing that trips up every caller):

    - MLB, WNBA: single calendar year. `fetch("MLB", 2024)` → 2024 season.
    - NBA, NHL, NFL: starting year of a two-year season.
      `fetch("NBA", 2024)` → 2024-25 season.
"""

from __future__ import annotations

from datetime import date

from . import mlb, nba, nfl, nhl, wnba

__version__ = "0.1.0"

LEAGUES = ("MLB", "NBA", "NHL", "NFL", "WNBA")

_FETCHERS = {
    "MLB": mlb.fetch,
    "NBA": nba.fetch,
    "NHL": nhl.fetch,
    "NFL": nfl.fetch,
    "WNBA": wnba.fetch,
}


def fetch(league: str, year: int) -> dict[str, date | None]:
    """Return season boundaries for `league` and `year`.

    Args:
        league: One of MLB / NBA / NHL / NFL / WNBA (case-insensitive).
        year: Calendar year for MLB/WNBA; starting year for NBA/NHL/NFL.

    Returns:
        A dict with four keys:
          - regular_season_start: date | None
          - regular_season_end:   date | None
          - playoff_start:        date | None
          - playoff_end:          date | None

        Any boundary that hasn't happened yet (e.g. `playoff_end` queried
        mid-season) comes back as None rather than raising.

    Raises:
        ValueError: if `league` isn't one of the supported leagues.
    """
    key = league.upper()
    if key not in _FETCHERS:
        raise ValueError(
            f"Unknown league {league!r}. Supported: {', '.join(LEAGUES)}"
        )
    return _FETCHERS[key](year)


__all__ = ["fetch", "LEAGUES", "mlb", "nba", "nhl", "nfl", "wnba"]
