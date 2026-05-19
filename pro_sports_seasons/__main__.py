"""CLI: `python -m pro_sports_seasons <league> <year>`.

Example:
    $ python -m pro_sports_seasons NHL 2024
    NHL 2024-25:
      Regular Season:  2024-10-04 → 2025-04-18
      Playoffs:        2025-04-19 → 2025-06-18
"""

from __future__ import annotations

import argparse
import sys

from . import LEAGUES, fetch


def _fmt_date(d) -> str:
    return d.isoformat() if d is not None else "—"


def _season_label(league: str, year: int) -> str:
    if league in ("MLB", "WNBA"):
        return f"{league} {year}"
    return f"{league} {year}-{str(year + 1)[2:]}"


def _print(league: str, year: int, bounds: dict) -> None:
    print(f"{_season_label(league, year)}:")
    rs = (_fmt_date(bounds["regular_season_start"]), _fmt_date(bounds["regular_season_end"]))
    po = (_fmt_date(bounds["playoff_start"]), _fmt_date(bounds["playoff_end"]))
    print(f"  Regular Season:  {rs[0]} → {rs[1]}")
    print(f"  Playoffs:        {po[0]} → {po[1]}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pro-sports-seasons",
        description="Fetch regular-season and playoff date ranges for the five major US pro leagues.",
    )
    parser.add_argument("league", choices=LEAGUES + tuple(l.lower() for l in LEAGUES),
                        help="One of: " + ", ".join(LEAGUES))
    parser.add_argument("year", type=int,
                        help="Calendar year for MLB/WNBA; starting year for NBA/NHL/NFL")
    args = parser.parse_args(argv)

    league = args.league.upper()
    bounds = fetch(league, args.year)
    _print(league, args.year, bounds)
    return 0


if __name__ == "__main__":
    sys.exit(main())
