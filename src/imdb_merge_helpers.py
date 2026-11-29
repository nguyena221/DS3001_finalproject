"""Shared IMDb download/reading helpers. Imported; do not run directly."""
import csv
import gzip
import time
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]

def now():
    return datetime.now(timezone.utc).isoformat()

def known(value):
    return "" if value in (None, "\\N") else value

def items(value):
    return known(value).split(",") if known(value) else []

def download(name, folder):
    path = folder / f"{name}.tsv.gz"
    if path.exists():
        print(f"Using saved {path.name}", flush=True)
        return path
    url = f"https://datasets.imdbws.com/{path.name}"
    temporary = path.with_suffix(".part")
    print(f"Downloading {path.name}...", flush=True)
    with urlopen(Request(url, headers={"User-Agent": "DS3001-MovieProject/0.3"}), timeout=120) as response:
        metadata = {"url": url, "started_at_utc": now(),
                    "last_modified": response.headers.get("Last-Modified")}
        size, last = 0, time.monotonic()
        with temporary.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
                size += len(chunk)
                if time.monotonic() - last > 20:
                    print(f"  Downloaded {size / 1024**2:.0f} MiB", flush=True)
                    last = time.monotonic()
    metadata.update(completed_at_utc=now(), bytes=size)
    temporary.replace(path)
    path.with_suffix(".provenance.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return path

def scan(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)
