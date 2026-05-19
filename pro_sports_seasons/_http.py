"""Minimal HTTP wrapper — GET with exponential backoff + rate-limit awareness.

Small subset of what a full HTTP client would do. We only need GET, JSON,
retry on connection/429/5xx, fail-fast on 404/422, and per-call rate-limit
delays. requests is the only third-party dependency.
"""

from __future__ import annotations

import logging
import time

import requests

log = logging.getLogger(__name__)

ESPN_API_DELAY = 0.6
MLB_API_DELAY = 0.3


def fetch_json(url, *, params=None, headers=None, max_retries=3, timeout=15, delay=0):
    """GET with exponential backoff. Returns parsed JSON or None.

    Args:
        delay: seconds to sleep before the first attempt (rate-limiting).

    Non-retryable errors (404, 422) return None immediately.
    Retryable errors (timeout, connection, 429, 5xx) are retried with backoff.
    """
    if delay > 0:
        time.sleep(delay)
    backoff = 1
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=timeout)
            if resp.status_code in (404, 422):
                return None
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 5))
                log.warning("Rate limited on %s, waiting %ds", url, retry_after)
                time.sleep(retry_after)
                continue
            resp.raise_for_status()
            return resp.json()
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            if attempt == max_retries - 1:
                log.warning("Network error %s: %s", url, e)
                return None
            time.sleep(backoff)
            backoff *= 2
        except (requests.RequestException, ValueError) as e:
            log.warning("API error %s: %s", url, e)
            return None
