"""Summary numbers used by the dashboard, the EDA report and the README."""

from __future__ import annotations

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
