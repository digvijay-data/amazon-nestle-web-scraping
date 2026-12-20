"""Polite fetching of Amazon India search pages.

Respect the website's terms of use and robots.txt: run small, infrequent jobs for
learning/research, keep the delay between requests, and don't redistribute the data.
"""

from __future__ import annotations

import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

SEARCH_URL = "https://www.amazon.in/s"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9",
}


class BlockedError(RuntimeError):
    """Amazon returned a CAPTCHA / robot-check page instead of results."""


def make_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers.update(HEADERS)
    return session


def fetch_search_page(session: requests.Session, query: str, page: int, timeout: float = 20) -> str:
    response = session.get(SEARCH_URL, params={"k": query, "page": page}, timeout=timeout)
    response.raise_for_status()
    html = response.text
    if "captcha" in html.lower() and "s-search-result" not in html:
        raise BlockedError("Amazon served a robot check; try again later or lower the request rate.")
    return html


def fetch_pages(query: str = "nestle food", pages: int = 5, delay: float = 3.0):
    """Yield (page_number, html) for each results page, waiting `delay` seconds between requests."""
    session = make_session()
    for page in range(1, pages + 1):
        if page > 1:
            time.sleep(delay)
        yield page, fetch_search_page(session, query, page)
