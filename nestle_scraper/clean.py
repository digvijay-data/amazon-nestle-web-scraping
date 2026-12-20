"""Cleaning, de-duplication and enrichment (brand, category, price band, pack size, price per 100 g)."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from nestle_scraper.pack import parse_pack, price_per_100

# Brand keyword (lower case, matched at word start in brand/title) -> (brand, category)
BRANDS = [
    ("cerelac", "Cerelac", "Infant & toddler nutrition"),
    ("nestum", "Nestum", "Infant & toddler nutrition"),
    ("lactogen", "Lactogen", "Infant & toddler nutrition"),
    ("lactogrow", "Lactogrow", "Infant & toddler nutrition"),
    ("ceregrow", "Ceregrow", "Infant & toddler nutrition"),
    ("nestogen", "Nestogen", "Infant & toddler nutrition"),
    ("nangrow", "Nangrow", "Infant & toddler nutrition"),
    ("nan", "NAN", "Infant & toddler nutrition"),
    ("supercoat", "Purina Supercoat", "Pet care"),
    ("friskies", "Friskies", "Pet care"),
    ("felix", "Felix", "Pet care"),
    ("fancy feast", "Fancy Feast", "Pet care"),
    ("purina", "Purina", "Pet care"),
    ("nescafe", "Nescafé", "Coffee & beverages"),
    ("nescafé", "Nescafé", "Coffee & beverages"),
    ("milo", "Milo", "Coffee & beverages"),
    ("nesquik", "Nesquik", "Coffee & beverages"),
    ("nestea", "Nestea", "Coffee & beverages"),
    ("maggi", "Maggi", "Noodles & cooking"),
    ("kitkat", "KitKat", "Chocolate & confectionery"),
    ("kit kat", "KitKat", "Chocolate & confectionery"),
    ("munch", "Munch", "Chocolate & confectionery"),
    ("milkybar", "Milkybar", "Chocolate & confectionery"),
    ("rowntree", "Rowntree's", "Chocolate & confectionery"),
    ("polo", "Polo", "Chocolate & confectionery"),
    ("after eight", "After Eight", "Chocolate & confectionery"),
    ("quality street", "Quality Street", "Chocolate & confectionery"),
    ("resource", "Resource", "Health science"),
    ("peptamen", "Peptamen", "Health science"),
    ("everyday", "Everyday", "Dairy & whiteners"),
    ("milkmaid", "Milkmaid", "Dairy & whiteners"),
    ("a+", "Nestlé a+", "Dairy & whiteners"),
]
# Listings that matched "nestle food" but are sold under another brand or as gift hampers.
OTHER_SELLERS = ["slurrp farm", "sfu e com", "senso"]
HAMPER_WORDS = ["hamper", "gift combo", "valentine", "teddy"]

PRICE_BANDS = [0, 200, 500, 1000, 2500, np.inf]
PRICE_LABELS = ["Under ₹200", "₹200-499", "₹500-999", "₹1,000-2,499", "₹2,500+"]


def parse_price(value) -> float:
    """'₹1,299' / '1,299.' / '1299' -> 1299.0; anything unparseable -> NaN."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(value))
    return float(m.group(0).replace(",", "")) if m else np.nan


def parse_rating(value) -> float:
    """'4.3 out of 5 stars' -> 4.3. Missing or 0 means "not rated" -> NaN (not zero!)."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    m = re.search(r"\d+(?:\.\d+)?", str(value))
    if not m:
        return np.nan
    rating = float(m.group(0))
    return rating if 0 < rating <= 5 else np.nan


def parse_reviews(value) -> float:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    m = re.search(r"\d[\d,]*", str(value))
    return float(m.group(0).replace(",", "")) if m else np.nan


def classify(text: str) -> tuple[str, str]:
    """(brand, category) for a brand line or product title."""
    low = f" {str(text).lower()} "
    if any(w in low for w in HAMPER_WORDS):
        return "Gift hamper (reseller)", "Gift hampers"
    for seller in OTHER_SELLERS:
        if seller in low:
            return str(text).strip().title() if len(text) < 30 else seller.title(), "Other brands / resellers"
    for key, brand, category in BRANDS:
        if re.search(rf"(?<![a-z]){re.escape(key)}(?![a-z])", low):
            return brand, category
    if "nestl" in low:
        return "Nestlé (unspecified)", "Nestlé (unspecified)"
    return "Other brand", "Other brands / resellers"


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Raw scraped rows -> one clean row per product listing.

    Accepts both the new scraper output (title, brand_line, price_raw, ...) and the
    original snapshot format (Name, Price, Rating).
    """
    if "Name" in df.columns:  # original 2026 snapshot
        df = df.rename(columns={"Name": "title", "Price": "price_raw", "Rating": "rating_raw"})
    out = pd.DataFrame({
        "asin": df.get("asin", pd.Series([None] * len(df))),
        "title": df["title"].astype(str).str.strip(),
        "price": df["price_raw"].map(parse_price),
        "rating": df["rating_raw"].map(parse_rating),
        "reviews": df.get("reviews_raw", pd.Series([np.nan] * len(df))).map(parse_reviews),
    })
    brand_source = df.get("brand_line", pd.Series([None] * len(df))).fillna("") + " " + out["title"]
    classified = brand_source.map(classify)
    out["brand"] = classified.str[0]
    out["category"] = classified.str[1]
    # Brand-only titles (from the first scraper version) carry no product detail.
    out["title_is_brand_only"] = out["title"].str.split().str.len() <= 3

    out = out.dropna(subset=["price"])
    out = out[out["price"] > 0]
    key = out["asin"].where(out["asin"].notna(), out["title"] + "|" + out["price"].astype(str))
    out = out.loc[~key.duplicated()].reset_index(drop=True)
    out["price_band"] = pd.cut(out["price"], PRICE_BANDS, labels=PRICE_LABELS, right=False).astype(str)
    # Pack size from the title -> a fair comparison across pack sizes (₹ per 100 g or 100 ml)
    packs = out["title"].map(parse_pack)
    out["pack_amount"] = packs.str[0]
    out["pack_unit"] = packs.str[1]
    out["units_in_pack"] = packs.str[2]
    out["price_per_100"] = [price_per_100(p, a) for p, a in zip(out["price"], out["pack_amount"], strict=True)]
    return out
