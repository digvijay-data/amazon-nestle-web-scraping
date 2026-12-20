"""Turn one Amazon search-results page (HTML) into product records.

Kept separate from the network code so it can be tested on saved HTML.
"""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

RESULT_SELECTOR = {"data-component-type": "s-search-result"}


def _text(node) -> str | None:
    return " ".join(node.get_text(" ", strip=True).split()) if node else None


def parse_title_and_brand(item) -> tuple[str | None, str | None]:
    """Amazon shows some results with TWO <h2> tags: a short brand line ("PURINA") and
    the real product title. The first version of this scraper read only the first <h2>,
    so many rows got the brand instead of the product name. Take the longest heading as
    the title and a shorter one, if any, as the brand.
    """
    headings = [t for t in (_text(h) for h in item.find_all("h2")) if t]
    if not headings:
        return None, None
    title = max(headings, key=len)
    shorter = [h for h in headings if h != title]
    brand = shorter[0] if shorter else None
    return title, brand


def parse_item(item) -> dict | None:
    title, brand = parse_title_and_brand(item)
    price = item.select_one("span.a-price:not(.a-text-price) span.a-offscreen") or item.select_one(
        "span.a-price-whole"
    )
    if not title or not price:
        return None  # unavailable / no price shown
    rating = item.select_one("span.a-icon-alt")
    reviews = item.select_one("[aria-label$='ratings'], [aria-label$='rating'], span.s-underline-text")
    link = item.select_one("h2 a[href], a.a-link-normal[href*='/dp/']")
    reviews_text = None
    if reviews:
        reviews_text = reviews.get("aria-label") or _text(reviews)
    return {
        "asin": item.get("data-asin") or None,
        "title": title,
        "brand_line": brand,
        "price_raw": _text(price),
        "rating_raw": _text(rating),
        "reviews_raw": reviews_text,
        "sponsored": bool(item.find(string=re.compile(r"^\s*Sponsored\s*$"))),
        "url": ("https://www.amazon.in" + link["href"].split("?")[0]) if link else None,
    }


def parse_search_page(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for item in soup.find_all("div", RESULT_SELECTOR):
        record = parse_item(item)
        if record:
            records.append(record)
    return records
