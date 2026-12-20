"""Summary numbers used by the dashboard, the EDA report and the README."""

from __future__ import annotations

import re

import pandas as pd


def kpis(df: pd.DataFrame) -> dict:
    rated = df["rating"].dropna()
    return {
        "listings": int(len(df)),
        "brands": int(df["brand"].nunique()),
        "median_price": float(df["price"].median()) if len(df) else 0.0,
        "avg_rating": round(float(rated.mean()), 2) if len(rated) else None,
        "rated_share": round(len(rated) / len(df), 3) if len(df) else 0.0,
    }


def category_summary(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("category")
    out = pd.DataFrame({
        "listings": g.size(),
        "median_price": g["price"].median(),
        "min_price": g["price"].min(),
        "max_price": g["price"].max(),
        "avg_rating": g["rating"].mean().round(2),
        "rated": g["rating"].count(),
    })
    return out.sort_values("listings", ascending=False)


def value_picks(df: pd.DataFrame, min_rating: float = 4.3, n: int = 10) -> pd.DataFrame:
    """Well-rated listings with a real product title, cheapest first within each category."""
    picks = df[(df["rating"] >= min_rating) & ~df["title_is_brand_only"]].sort_values(["category", "price"])
    return picks.groupby("category").head(2).head(n)


def price_rating_correlation(df: pd.DataFrame) -> float | None:
    rated = df.dropna(subset=["rating"])
    if len(rated) < 3:
        return None
    return round(spearman(rated["price"], rated["rating"]), 3)


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Spearman rank correlation without SciPy (Pearson correlation of the ranks)."""
    return float(x.rank().corr(y.rank()))


def brand_share(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Share of listings and price positioning of the top brands."""
    g = df.groupby("brand")
    out = pd.DataFrame({
        "listings": g.size(),
        "share": (g.size() / len(df)).round(3),
        "median_price": g["price"].median(),
        "avg_rating": g["rating"].mean().round(2),
    }).sort_values("listings", ascending=False)
    return out.head(n)


def unit_price_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Median ₹ per 100 g (or 100 ml) by category, for listings whose pack size is known."""
    sized = df.dropna(subset=["price_per_100"])
    g = sized.groupby(["category", "pack_unit"])
    out = pd.DataFrame({
        "listings": g.size(),
        "median_per_100": g["price_per_100"].median().round(1),
        "min_per_100": g["price_per_100"].min().round(1),
        "max_per_100": g["price_per_100"].max().round(1),
    }).reset_index()
    return out.sort_values("median_per_100")


def cheapest_per_100(df: pd.DataFrame, n_per_category: int = 2) -> pd.DataFrame:
    """Lowest ₹ per 100 g/ml in each category (excludes gift hampers and resellers)."""
    sized = df.dropna(subset=["price_per_100"])
    sized = sized[~sized["category"].isin(["Gift hampers", "Other brands / resellers"])]
    return sized.sort_values(["category", "price_per_100"]).groupby("category").head(n_per_category)


_SIZE_WORDS = re.compile(r"\d+(?:\.\d+)?\s*(?:kgs?|gms?|g|ml|l|oz)?|\b(?:pack|packet|of|x|pcs|count|each)\b")


def _line_words(title: str) -> set[str]:
    """Words that name the product line, without sizes: 'Supercoat Adult Dry Dog Food Chicken'."""
    head = str(title).lower().split("|")[0]
    return set(re.findall(r"[a-z]{3,}", _SIZE_WORDS.sub(" ", head)))


# Words that make two otherwise similar titles different products
VARIANT_WORDS = {"puppy", "adult", "kitten", "senior", "mini", "chunky", "peanut", "peanuts", "classic",
                 "caramel", "strawberry", "blueberry", "drink", "dark", "white", "stage"}


def bulk_savings(df: pd.DataFrame, min_similarity: float = 0.6) -> pd.DataFrame:
    """Same product in a small and a big pack: how much cheaper per 100 g the big pack is.

    Conservative matching: same brand, at least 60% of the title words shared (sizes
    removed) and the same variant words (puppy/adult, flavour...), e.g. Supercoat Adult
    2 kg vs 20 kg. Different products of one brand are never compared.
    """
    rows = []
    sized = df.dropna(subset=["price_per_100"])
    for (brand, unit), g in sized.groupby(["brand", "pack_unit"]):
        items = list(g.itertuples())
        best = None
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                if a.pack_amount == b.pack_amount:
                    continue
                wa, wb = _line_words(a.title), _line_words(b.title)
                if not wa or len(wa & wb) / len(wa | wb) < min_similarity:
                    continue
                if wa & VARIANT_WORDS != wb & VARIANT_WORDS:
                    continue
                small, big = (a, b) if a.pack_amount < b.pack_amount else (b, a)
                ratio = big.pack_amount / small.pack_amount
                if best is None or ratio > best[0]:
                    best = (ratio, small, big)
        if best:
            _, small, big = best
            rows.append({
                "brand": brand, "unit": unit,
                "small_title": small.title.split("|")[0].strip(), "small_pack": small.pack_amount,
                "small_per_100": small.price_per_100,
                "big_title": big.title.split("|")[0].strip(), "big_pack": big.pack_amount,
                "big_per_100": big.price_per_100,
                "saving": round(1 - big.price_per_100 / small.price_per_100, 3),
            })
    cols = ["brand", "unit", "small_title", "small_pack", "small_per_100", "big_title", "big_pack",
            "big_per_100", "saving"]
    return pd.DataFrame(rows, columns=cols).sort_values("saving", ascending=False).reset_index(drop=True)


def data_quality(df: pd.DataFrame) -> dict:
    """How complete the scraped data is, so every chart can be read with the right caveats."""
    n = len(df)
    return {
        "listings": n,
        "full_title": round(float((~df["title_is_brand_only"]).mean()), 3) if n else 0.0,
        "rated": round(float(df["rating"].notna().mean()), 3) if n else 0.0,
        "pack_size_known": round(float(df["price_per_100"].notna().mean()), 3) if n else 0.0,
        "pack_size_known_of_full_titles": round(float(
            df.loc[~df["title_is_brand_only"], "price_per_100"].notna().mean()), 3) if n else 0.0,
        "hampers_and_resellers": int(df["category"].isin(["Gift hampers", "Other brands / resellers"]).sum()),
    }
