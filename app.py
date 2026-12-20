"""Streamlit dashboard for the cleaned Amazon India Nestlé listings.

Run:  streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from nestle_scraper.analysis import (
    brand_share,
    bulk_savings,
    category_summary,
    cheapest_per_100,
    data_quality,
    kpis,
    price_rating_correlation,
    unit_price_summary,
    value_picks,
)
from nestle_scraper.clean import PRICE_LABELS

DATA = Path(__file__).parent / "data" / "processed" / "products_clean.csv"
BLUE = "#1f5aa6"

st.set_page_config(page_title="Nestlé on Amazon India", page_icon="🛒", layout="wide")


@st.cache_data
def load() -> pd.DataFrame:
    return pd.read_csv(DATA)


df = load()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
categories = sorted(df["category"].unique())
chosen = st.sidebar.multiselect("Category", categories, placeholder="All categories") or categories
lo, hi = int(df["price"].min()), int(df["price"].max())
price = st.sidebar.slider("Price (₹)", lo, hi, (lo, hi), step=10)
rated_only = st.sidebar.checkbox("Only rated listings", value=False)
search = st.sidebar.text_input("Search title or brand")

view = df[df["category"].isin(chosen) & df["price"].between(*price)]
if rated_only:
    view = view[view["rating"].notna()]
if search:
    mask = view["title"].str.contains(search, case=False, na=False) | view["brand"].str.contains(
        search, case=False, na=False)
    view = view[mask]

st.sidebar.caption(
    f"Snapshot of Amazon India search results for \"nestle food\" (5 pages), July 2026. "
    f"{len(df)} unique listings after cleaning."
)

# ---------------- Header + KPIs ----------------
st.title("🛒 Nestlé products on Amazon India")
st.caption("Web-scraped search results → cleaned, de-duplicated and categorised → analysed.")

k = kpis(view) if len(view) else None
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Listings", k["listings"] if k else 0)
c2.metric("Brands", k["brands"] if k else 0)
c3.metric("Median price", f"₹{k['median_price']:,.0f}" if k else "-")
c4.metric("Average rating", f"{k['avg_rating']:.2f} ★" if k and k["avg_rating"] else "-")
c5.metric("Listings with a rating", f"{k['rated_share']:.0%}" if k else "-")

if view.empty:
    st.warning("No listings match these filters.")
    st.stop()

tab_overview, tab_price, tab_unit, tab_value, tab_data = st.tabs(
    ["Categories & brands", "Price & rating", "Price per 100 g", "Value picks", "Data quality & data"])

with tab_overview:
    summary = category_summary(view).reset_index()
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Listings by category")
        bars = alt.Chart(summary).mark_bar(color=BLUE).encode(
            x=alt.X("listings:Q", title="Listings"),
            y=alt.Y("category:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
            tooltip=["category", "listings", alt.Tooltip("median_price:Q", format=",.0f"), "avg_rating"],
        )
        st.altair_chart(bars, use_container_width=True)
    with right:
        st.subheader("Brand share of listings")
        brands = brand_share(view).reset_index()
        st.altair_chart(alt.Chart(brands).mark_bar(color="#7a9cc6").encode(
            x=alt.X("share:Q", axis=alt.Axis(format="%"), title="Share of listings"),
            y=alt.Y("brand:N", sort="-x", title=None),
            tooltip=["brand", "listings", alt.Tooltip("share:Q", format=".0%"),
                     alt.Tooltip("median_price:Q", format=",.0f", title="median ₹"), "avg_rating"]),
            use_container_width=True)
    st.dataframe(
        summary.rename(columns={"category": "Category", "listings": "Listings", "median_price": "Median ₹",
                                "min_price": "Min ₹", "max_price": "Max ₹", "avg_rating": "Avg ★",
                                "rated": "Rated"}),
        hide_index=True, use_container_width=True,
    )

with tab_price:
    left, right = st.columns(2)
    with left:
        st.subheader("Price bands")
        bands = view["price_band"].value_counts().reindex(PRICE_LABELS, fill_value=0)
        bands = bands.rename_axis("band").reset_index(name="listings")
        st.altair_chart(alt.Chart(bands).mark_bar(color=BLUE).encode(
            x=alt.X("band:N", sort=PRICE_LABELS, title=None), y="listings:Q", tooltip=["band", "listings"]),
            use_container_width=True)
    with right:
        st.subheader("Price by category (₹, log scale)")
        st.altair_chart(alt.Chart(view).mark_boxplot(color=BLUE).encode(
            x=alt.X("price:Q", scale=alt.Scale(type="log"), title="Price (₹)"),
            y=alt.Y("category:N", title=None, axis=alt.Axis(labelLimit=220))), use_container_width=True)
    st.subheader("Does a higher price mean a better rating?")
    rated = view.dropna(subset=["rating"])
    corr = price_rating_correlation(view)
    st.altair_chart(alt.Chart(rated).mark_circle(size=70, opacity=0.6, clip=True).encode(
        x=alt.X("price:Q", scale=alt.Scale(type="log"), title="Price (₹, log)"),
        y=alt.Y("rating:Q", scale=alt.Scale(domain=[2.5, 5.1]), title="Rating"),
        color=alt.Color("category:N", legend=alt.Legend(orient="bottom", columns=4)),
        tooltip=["title", "brand", "price", "rating"]), use_container_width=True)
    if corr is not None:
        st.caption(f"Spearman correlation between price and rating: {corr:+.2f} "
                   f"({'weak' if abs(corr) < 0.3 else 'moderate'}). Ratings cluster at 4.2-4.6 at every price.")

with tab_unit:
    sized = view.dropna(subset=["price_per_100"])
    st.caption(f"Pack size read from the title for {len(sized)} of {len(view)} listings "
               "(brand-only titles from the first scraper version have no size). Prices per 100 g, "
               "or per 100 ml for drinks.")
    if sized.empty:
        st.info("No listings with a pack size in this selection.")
    else:
        left, right = st.columns([3, 2])
        with left:
            st.subheader("Median ₹ per 100 g by category")
            ups = unit_price_summary(sized)
            ups["label"] = ups["category"] + ups["pack_unit"].map({"g": "", "ml": " (drinks, per 100 ml)"})
            st.altair_chart(alt.Chart(ups).mark_bar(color=BLUE).encode(
                x=alt.X("median_per_100:Q", title="Median ₹ per 100 g / 100 ml"),
                y=alt.Y("label:N", sort="x", title=None, axis=alt.Axis(labelLimit=240)),
                tooltip=["category", "pack_unit", "listings", "median_per_100", "min_per_100", "max_per_100"]),
                use_container_width=True)
        with right:
            st.subheader("Bulk packs: same product, bigger pack")
            bulk = bulk_savings(sized)
            if bulk.empty:
                st.info("No product is listed in two pack sizes in this selection.")
            for row in bulk.itertuples():
                st.metric(f"{row.brand}: {row.big_pack / 1000:g} kg vs {row.small_pack / 1000:g} kg",
                          f"₹{row.big_per_100:,.1f} / 100 g", f"{-row.saving:.0%} per 100 g", delta_color="inverse")
        st.subheader("Cheapest per 100 g in each category")
        cheap = cheapest_per_100(sized)
        st.dataframe(cheap[["category", "title", "price", "pack_amount", "pack_unit", "price_per_100"]].rename(
            columns={"category": "Category", "title": "Product", "price": "Price ₹", "pack_amount": "Pack",
                     "pack_unit": "Unit", "price_per_100": "₹ / 100"}),
            hide_index=True, use_container_width=True)

with tab_value:
    st.subheader("Best value: rated 4.3★+ and cheapest in their category")
    picks = value_picks(view)
    if picks.empty:
        st.info("No rated listings with full titles in this selection.")
    else:
        st.dataframe(picks[["category", "title", "price", "rating"]].rename(columns={
            "category": "Category", "title": "Product", "price": "Price ₹", "rating": "Rating"}),
            hide_index=True, use_container_width=True)

with tab_data:
    q = data_quality(view)
    st.subheader("How complete is the scraped data?")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Full product title", f"{q['full_title']:.0%}")
    d2.metric("Has a rating", f"{q['rated']:.0%}")
    d3.metric("Pack size known", f"{q['pack_size_known']:.0%}",
              help=f"{q['pack_size_known_of_full_titles']:.0%} of listings with a full title")
    d4.metric("Hampers / resellers", q["hampers_and_resellers"])
    st.caption("The first scraper version stored only the brand line as the title, so most listings have no "
               "size. Re-running `python -m nestle_scraper.pipeline scrape` collects full titles and reviews.")
    st.subheader(f"{len(view)} listings")
    st.dataframe(view[["title", "brand", "category", "price", "rating", "price_band", "pack_amount", "pack_unit",
                       "price_per_100"]],
                 hide_index=True, use_container_width=True)
    st.download_button("📥 Download filtered CSV", view.to_csv(index=False).encode("utf-8"),
                       "nestle_amazon_filtered.csv", "text/csv")

st.markdown("---")
st.caption("Built by Digvijay Chauhan · Data: public Amazon India search results, collected for learning purposes.")
