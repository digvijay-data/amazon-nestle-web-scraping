import math
from pathlib import Path

import pandas as pd
import pytest

from nestle_scraper.clean import classify, clean_products, parse_price, parse_rating, parse_reviews
from nestle_scraper.parser import parse_search_page

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("raw,expected", [("₹1,299.00", 1299.0), ("2,099", 2099.0), ("112", 112.0), ("1,299.", 1299.0)])
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "Currently unavailable", float("nan")])
def test_parse_price_missing(raw):
    assert math.isnan(parse_price(raw))


def test_parse_rating_treats_zero_and_missing_as_not_rated():
    assert parse_rating("4.3 out of 5 stars") == 4.3
    assert parse_rating(4.5) == 4.5
    assert math.isnan(parse_rating(0))  # the original dataset stored missing ratings as 0
    assert math.isnan(parse_rating(None))


def test_parse_reviews():
    assert parse_reviews("2,315 ratings") == 2315
    assert math.isnan(parse_reviews(None))


@pytest.mark.parametrize("text,brand,category", [
    ("PURINA SUPERCOAT Puppy Dry Dog Food", "Purina Supercoat", "Pet care"),
    ("Nestlé CERELAC Baby Cereal", "Cerelac", "Infant & toddler nutrition"),
    ("NAN", "NAN", "Infant & toddler nutrition"),
    ("Nescafe", "Nescafé", "Coffee & beverages"),
    ("MAGGI 2-Minute Noodles", "Maggi", "Noodles & cooking"),
    ("Nestle Kitkat Chocolate Bar", "KitKat", "Chocolate & confectionery"),
    ("Nestle and Dairy Milk Gift Combo | Valentine Chocolate Hamper", "Gift hamper (reseller)", "Gift hampers"),
    ("Nestlé", "Nestlé (unspecified)", "Nestlé (unspecified)"),
    ("Horlicks", "Other brand", "Other brands / resellers"),
])
def test_classify(text, brand, category):
    assert classify(text) == (brand, category)


def test_nan_does_not_match_inside_words():
    assert classify("Banana chips")[1] != "Infant & toddler nutrition"


def test_clean_new_scraper_output():
    df = clean_products(pd.DataFrame(parse_search_page(
        (ROOT / "tests/fixtures/search_page.html").read_text(encoding="utf-8"))))
    assert len(df) == 3
    purina = df.iloc[0]
    assert purina["price"] == 2099 and purina["rating"] == 4.4 and purina["reviews"] == 2315
    assert purina["brand"] == "Purina Supercoat" and not purina["title_is_brand_only"]
    assert math.isnan(df.iloc[2]["rating"])


def test_clean_original_snapshot():
    raw = pd.read_csv(ROOT / "data/raw/amazon_nestle_products_2026-07.csv")
    df = clean_products(raw)
    assert len(raw) == 234
    assert len(df) == 189  # exact duplicates removed
    assert df["rating"].min() > 0  # no fake zero ratings
    assert df["rating"].isna().sum() == 44
    assert not df.duplicated(subset=["title", "price"]).any()
    assert set(df["price_band"]) <= {"Under ₹200", "₹200-499", "₹500-999", "₹1,000-2,499", "₹2,500+"}


def test_processed_file_is_up_to_date():
    raw = pd.read_csv(ROOT / "data/raw/amazon_nestle_products_2026-07.csv")
    saved = pd.read_csv(ROOT / "data/processed/products_clean.csv")
    fresh = clean_products(raw)
    assert len(saved) == len(fresh)
    assert saved["category"].tolist() == fresh["category"].tolist()
