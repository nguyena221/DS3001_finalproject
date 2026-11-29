"""Wikidata requests and retries; imported by collect_us_registry.py."""

import json
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path

COOLDOWN_FILE = Path(__file__).resolve().parents[1] / "data/cache/wikidata_retry_after.json"


def wait_with_progress(seconds, label):
    """Show progress during server-requested waits, without retrying early."""
    deadline = time.monotonic() + seconds
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        print(f"  {label}: {remaining:.0f}s remaining ({datetime.now().astimezone():%H:%M:%S})", flush=True)
        time.sleep(min(30, remaining))


NEXT_QUERY_AT = 0.0
NEXT_API_AT = 0.0


def get_json(url, user_agent):
    """Make sequential requests; retry temporary server failures politely."""
    global NEXT_QUERY_AT, NEXT_API_AT
    is_query = url.startswith("https://query.wikidata.org/")
    is_api = url.startswith("https://www.wikidata.org/w/api.php")
    if is_query and COOLDOWN_FILE.exists():
        remaining = json.loads(COOLDOWN_FILE.read_text())["retry_at"] - time.time()
        if remaining > 0:
            raise SystemExit(f"Wikidata previously requested a pause. Wait at least {remaining:.0f}s before another query. Saved IMDb downloads will be reused.")
    for attempt in range(3):
        try:
            if is_query:
                remaining = NEXT_QUERY_AT - time.monotonic()
                if remaining > 0:
                    print(f"  Waiting {remaining:.0f}s to respect the query rate limit...", flush=True)
                    wait_with_progress(remaining, "Request spacing")
                NEXT_QUERY_AT = time.monotonic() + 65
            if is_api:
                remaining = NEXT_API_AT - time.monotonic()
                if remaining > 0:
                    wait_with_progress(remaining, "Request spacing")
                NEXT_API_AT = time.monotonic() + 7
            if is_query:
                print(f"  Sending Wikidata query (attempt {attempt + 1}/3; {datetime.now().astimezone():%H:%M:%S}); request timeout 90s...", flush=True)
            request = Request(url, headers={"User-Agent": user_agent,
                                           "Accept": "application/json"})
            with urlopen(request, timeout=90) as response:
                result = json.load(response)
            if is_query:
                COOLDOWN_FILE.unlink(missing_ok=True)
            time.sleep(1)
            return result
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504):
                raise
            wait = error.headers.get("Retry-After", "")
            retry_seconds = 0
            if wait.isdigit():
                retry_seconds = int(wait)
            elif wait:
                try:
                    retry_seconds = max(0, (parsedate_to_datetime(wait) - datetime.now(timezone.utc)).total_seconds())
                except (TypeError, ValueError, OverflowError):
                    pass
            delay = max(65 if error.code == 429 else 5 * (attempt + 1), retry_seconds)
            if is_query and error.code == 429:
                COOLDOWN_FILE.parent.mkdir(parents=True, exist_ok=True)
                COOLDOWN_FILE.write_text(json.dumps({"retry_at": time.time() + delay}), encoding="utf-8")
            if attempt == 2:
                raise SystemExit(f"Wikidata request failed after 3 attempts (HTTP {error.code}). Downloads and completed batches are saved. For the US lookup, you can import Wikidata Query Service JSON with --registry-file PATH.")
            if delay > 120:
                raise SystemExit(f"Wikidata returned HTTP {error.code} and requested a {delay:.0f}s pause. Stopping instead of silently waiting. Do not retry before that delay has elapsed. IMDb downloads are saved. See README: Wikidata lookup recovery.")
            print(f"  HTTP {error.code}: waiting {delay:.0f}s before retry {attempt + 2}/3...", flush=True)
            wait_with_progress(delay, "Retry wait")
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            print("  Network error or timeout; retrying after a short pause...", flush=True)
            wait_with_progress(5 * (attempt + 1), "Network retry")
