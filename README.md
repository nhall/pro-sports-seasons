# pro-sports-seasons

Any app that does anything sports-aware eventually needs to answer "is league X in regular season right now?" That answer isn't on any clean public API. ESPN's scoreboard has it, but you have to scrape it month by month and infer the boundaries from the union of dates.

This wraps that for the five major US pro leagues: MLB, NBA, NHL, NFL, WNBA. Returns the four dates you actually want — regular season start/end and playoff start/end — for a given league and year.

```python
>>> from pro_sports_seasons import fetch
>>> fetch("NHL", 2024)
{'regular_season_start': datetime.date(2024, 10, 4),
 'regular_season_end':   datetime.date(2025, 4, 18),
 'playoff_start':        datetime.date(2025, 4, 19),
 'playoff_end':          datetime.date(2025, 6, 18)}
```

## Install

```
pip install pro-sports-seasons
```

Python 3.10+. One dependency: `requests`.

## Usage

Single entry point:

```python
from pro_sports_seasons import fetch

bounds = fetch("MLB", 2024)
bounds = fetch("NBA", 2024)
bounds = fetch("NHL", 2024)
bounds = fetch("NFL", 2024)
bounds = fetch("WNBA", 2024)
```

Or per-league imports if you'd rather:

```python
from pro_sports_seasons import nhl
bounds = nhl.fetch(2024)
```

CLI:

```
$ pro-sports-seasons NHL 2024
NHL 2024-25:
  Regular Season:  2024-10-04 → 2025-04-18
  Playoffs:        2025-04-19 → 2025-06-18
```

## The one thing that trips people up

**Season-year semantics differ by league.** Memorize this or you will be off by one year for half of them:

| League | Year argument means |
|---|---|
| MLB | Calendar year. `fetch("MLB", 2024)` → 2024 season. |
| WNBA | Calendar year. `fetch("WNBA", 2024)` → 2024 season. |
| NBA | Starting year. `fetch("NBA", 2024)` → 2024-25 season. |
| NHL | Starting year. `fetch("NHL", 2024)` → 2024-25 season. |
| NFL | Starting year. `fetch("NFL", 2024)` → 2024-25 season. |

The CLI's header (`NHL 2024-25:` vs `MLB 2024:`) reflects this so it's harder to misread when you eyeball the output.

## Return shape

Every fetch returns the same dict:

```python
{
    "regular_season_start": date | None,
    "regular_season_end":   date | None,
    "playoff_start":        date | None,
    "playoff_end":          date | None,
}
```

`None` means "no published games in that range yet." Mid-season, `playoff_end` will be `None`. Pre-season, all four can be `None`. The wrapper doesn't raise — it just returns whatever ESPN / the MLB Stats API actually has.

## Where the data comes from

| League | Source | Why |
|---|---|---|
| MLB | `statsapi.mlb.com` | Has a clean schedule endpoint with `gameType` per game (R / F / D / L / W). One call returns the full season. |
| NBA, NHL, NFL, WNBA | ESPN scoreboard (`site.api.espn.com/.../scoreboard`) | Public, unauthenticated. Returns up to a month per call, so we iterate the months that bracket the season. ESPN tags each event with `season.type` — 2 for regular, 3 for playoffs. |

No API key needed for any of this. Each call rate-limits itself (~0.6s between ESPN requests) so you don't get throttled if you fetch all five leagues back to back.

## What it doesn't do

- **Doesn't tell you if league X is in season *today*.** It returns dates; the "today is between regular_season_start and regular_season_end" check is one line in your code. Kept separate so you can decide what to do during the off-season gap or playoffs.
- **Doesn't cache.** Re-running `fetch()` re-fetches. If you're calling this often, wrap it in `@functools.lru_cache` or write the result to disk.
- **Doesn't fetch college, MLS, soccer, rugby, or anything ESPN-indexed beyond the five leagues here.** The plumbing (`_shared.collect_espn_dates`) is straightforward to point at other ESPN paths if you want to fork.
- **Doesn't promise historical accuracy past a few years back.** ESPN's scoreboard data thins out for older seasons — recent years are reliable, 5+ years back can have gaps.

## License

MIT.
