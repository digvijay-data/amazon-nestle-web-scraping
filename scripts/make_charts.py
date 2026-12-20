"""Static charts for the README.  Usage: python scripts/make_charts.py"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from nestle_scraper.analysis import category_summary, spearman  # noqa: E402

OUT = ROOT / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)
BLUE, GREY, RED = "#1f5aa6", "#c5ccd8", "#c93c3c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

raw = pd.read_csv(ROOT / "data/raw/amazon_nestle_products_2026-07.csv")
df = pd.read_csv(ROOT / "data/processed/products_clean.csv")

# 1. Categories: listings and median price
s = category_summary(df).iloc[::-1]
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
axes[0].barh(s.index, s["listings"], color=BLUE)
axes[0].set_title("Listings per category")
for i, v in enumerate(s["listings"]):
    axes[0].text(v + 0.5, i, str(v), va="center", fontsize=9)
axes[1].barh(s.index, s["median_price"], color="#7a9cc6")
axes[1].set_title("Median price (₹)")
for i, v in enumerate(s["median_price"]):
    axes[1].text(v + 15, i, f"₹{v:,.0f}", va="center", fontsize=9)
fig.suptitle(f"{len(df)} unique Nestlé-search listings on Amazon India (July 2026)", fontsize=12)
fig.tight_layout()
fig.savefig(OUT / "categories.png", dpi=150)
plt.close(fig)

# 2. The data-quality fix: missing ratings were stored as 0
fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=False)
axes[0].hist(raw["Rating"], bins=25, color=RED)
axes[0].set_title(f"Before: missing ratings stored as 0 (mean {raw['Rating'].mean():.2f}★)")
axes[0].set_xlabel("Rating")
axes[1].hist(df["rating"].dropna(), bins=15, color=BLUE)
axes[1].set_title(f"After: missing = not rated (mean {df['rating'].mean():.2f}★, {df['rating'].isna().sum()} unrated)")
axes[1].set_xlabel("Rating")
fig.tight_layout()
fig.savefig(OUT / "rating_fix.png", dpi=150)
plt.close(fig)

# 3. Price vs rating
rated = df.dropna(subset=["rating"])
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.scatter(rated["price"], rated["rating"], alpha=0.6, color=BLUE)
ax.set_xscale("log")
ax.set_xlabel("Price (₹, log scale)")
ax.set_ylabel("Rating")
corr = spearman(rated["price"], rated["rating"])
ax.set_title(f"Price vs rating: Spearman {corr:+.2f}, paying more barely moves the rating")
fig.tight_layout()
fig.savefig(OUT / "price_vs_rating.png", dpi=150)
plt.close(fig)
print("charts ->", OUT)

# 4. Price per 100 g by category (listings whose pack size is in the title)
from nestle_scraper.analysis import bulk_savings, unit_price_summary  # noqa: E402

ups = unit_price_summary(df)
ups = ups[ups["pack_unit"] == "g"].sort_values("median_per_100")
fig, ax = plt.subplots(figsize=(10, 4.4))
ax.barh(ups["category"], ups["median_per_100"], color=BLUE)
for i, (v, n) in enumerate(zip(ups["median_per_100"], ups["listings"], strict=True)):
    ax.text(v + 8, i, f"₹{v:,.0f}  (n={n})", va="center", fontsize=9)
ax.set_xlabel("Median ₹ per 100 g")
bulk = bulk_savings(df)
note = "; ".join(f"{r.brand}: big pack {r.saving:.0%} cheaper per 100 g" for r in bulk.itertuples())
ax.set_title("Price per 100 g by category (pack size parsed from the title)")
if note:
    fig.text(0.01, 0.01, note, fontsize=8.5, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "price_per_100g.png", dpi=150)
plt.close(fig)
print("unit-price chart ->", OUT / "price_per_100g.png")
