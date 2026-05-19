"""Shared helpers for ESPN-scoreboard-based season boundary fetchers."""

from __future__ import annotations

from datetime import date, datetime

from ._http import ESPN_API_DELAY, fetch_json

_ESPN_HEADERS = {"User-Agent": "pro-sports-seasons/0.1"}
_BOUNDARY_FIELDS = ("regular_season_start", "regular_season_end", "playoff_start", "playoff_end")


def empty_boundaries() -> dict[str, date | None]:
    """Return a boundaries dict with all four fields set to None."""
    return dict.fromkeys(_BOUNDARY_FIELDS, None)


def parse_espn_date(date_str: str) -> date | None:
    """Parse ESPN's ISO8601 timestamp (e.g. '2024-10-04T23:30Z') to a date."""
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00")).date()
    except (ValueError, AttributeError):
        return None


def collect_espn_dates(sport: str, months: list[tuple[int, int]]) -> dict[str, date | None]:
    """Fetch game dates from ESPN scoreboard month by month.

    Args:
        sport: ESPN path segment, e.g. "basketball/wnba" or "football/nfl".
        months: list of (year, month) tuples to query.

    Returns:
        boundaries dict; any field without games is None.

    ESPN's scoreboard endpoint returns up to a calendar month per call. We
    iterate the months that bracket the season and union the resulting dates.
    Regular-season games have `season.type == 2`; playoffs are `season.type == 3`.
    """
    url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/scoreboard"
    regular_dates: list[date] = []
    playoff_dates: list[date] = []

    for yr, mo in months:
        data = fetch_json(
            url,
            params={"dates": f"{yr}{mo:02d}", "calendartype": "whitelist", "limit": 200},
            headers=_ESPN_HEADERS,
            timeout=10,
            delay=ESPN_API_DELAY,
        )
        if not data:
            continue
        for event in data.get("events", []):
            game_date = parse_espn_date(event.get("date", ""))
            if game_date is None:
                continue
            season_type = (event.get("season") or {}).get("type", 2)
            if season_type == 2:
                regular_dates.append(game_date)
            elif season_type == 3:
                playoff_dates.append(game_date)

    return {
        "regular_season_start": min(regular_dates) if regular_dates else None,
        "regular_season_end": max(regular_dates) if regular_dates else None,
        "playoff_start": min(playoff_dates) if playoff_dates else None,
        "playoff_end": max(playoff_dates) if playoff_dates else None,
    }
