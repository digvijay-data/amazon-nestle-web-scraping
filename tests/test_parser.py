from pathlib import Path

from nestle_scraper.parser import parse_search_page

HTML = (Path(__file__).parent / "fixtures" / "search_page.html").read_text(encoding="utf-8")


def test_parses_only_priced_results():
    records = parse_search_page(HTML)
    assert [r["asin"] for r in records] == ["B0TEST0001", "B0TEST0002", "B0TEST0003"]


def test_two_heading_layout_takes_full_title_not_brand():
    # The original scraper stored "PURINA" here; the fix keeps the full product title.
    first = parse_search_page(HTML)[0]
    assert first["title"].startswith("PURINA SUPERCOAT Puppy All Breed Dry Dog Food")
    assert first["brand_line"] == "PURINA"


def test_price_prefers_current_price_over_strikethrough():
    first = parse_search_page(HTML)[0]
    assert first["price_raw"] == "₹2,099.00"


def test_rating_reviews_url_and_sponsored():
    first, second, third = parse_search_page(HTML)
    assert first["rating_raw"] == "4.4 out of 5 stars"
    assert first["reviews_raw"] == "2,315 ratings"
    assert first["url"] == "https://www.amazon.in/Purina-Supercoat-Puppy/dp/B0TEST0001/ref=sr_1_1"
    assert second["brand_line"] is None
    assert third["rating_raw"] is None and third["sponsored"] is True
    assert first["sponsored"] is False


def test_empty_page():
    assert parse_search_page("<html><body>No results</body></html>") == []
