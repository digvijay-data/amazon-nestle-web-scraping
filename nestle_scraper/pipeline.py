"""Command-line entry points.

  python -m nestle_scraper.pipeline scrape  --pages 5   # live scrape -> data/raw/<date>.csv
  python -m nestle_scraper.pipeline clean   [raw.csv]   # raw -> data/processed/products_clean.csv
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from nestle_scraper.clean import clean_products
from nestle_scraper.parser import parse_search_page

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_PATH = ROOT / "data" / "processed" / "products_clean.csv"
DEFAULT_RAW = RAW_DIR / "amazon_nestle_products_2026-07.csv"


def scrape(query: str, pages: int, delay: float) -> Path:
    from nestle_scraper.fetch import fetch_pages

    rows = []
    for page, html in fetch_pages(query, pages, delay):
        records = parse_search_page(html)
        print(f"page {page}: {len(records)} products")
        for r in records:
            r["page"] = page
        rows.extend(records)
    out = RAW_DIR / f"amazon_nestle_products_{date.today():%Y-%m-%d}.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"Saved {len(rows)} raw rows -> {out}")
    return out


def clean(raw_path: Path = DEFAULT_RAW) -> pd.DataFrame:
    df = clean_products(pd.read_csv(raw_path))
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    print(f"{raw_path.name}: {len(df)} clean listings -> {CLEAN_PATH}")
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scrape", help="scrape Amazon India search results, then clean")
    s.add_argument("--query", default="nestle food")
    s.add_argument("--pages", type=int, default=5)
    s.add_argument("--delay", type=float, default=3.0, help="seconds between requests")
    c = sub.add_parser("clean", help="clean a raw CSV")
    c.add_argument("raw", nargs="?", type=Path, default=DEFAULT_RAW)
    args = parser.parse_args()
    if args.command == "scrape":
        clean(scrape(args.query, args.pages, args.delay))
    else:
        clean(args.raw)


if __name__ == "__main__":
    main()
