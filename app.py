"""Streamlit dashboard for the cleaned Amazon India Nestlé listings.

Run:  streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from nestle_scraper.analysis import category_summary, kpis, price_rating_correlation, value_picks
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

tab_overview, tab_price, tab_value, tab_data = st.tabs(["Categories", "Price & rating", "Value picks", "Data"])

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
        st.subheader("Top brands")
        brands = view["brand"].value_counts().head(10).rename_axis("brand").reset_index(name="listings")
        st.altair_chart(alt.Chart(brands).mark_bar(color="#7a9cc6").encode(
            x="listings:Q", y=alt.Y("brand:N", sort="-x", title=None), tooltip=["brand", "listings"]),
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
    st.subheader(f"{len(view)} listings")
    st.dataframe(view[["title", "brand", "category", "price", "rating", "price_band"]],
                 hide_index=True, use_container_width=True)
    st.download_button("📥 Download filtered CSV", view.to_csv(index=False).encode("utf-8"),
                       "nestle_amazon_filtered.csv", "text/csv")

st.markdown("---")
st.caption("Built by Digvijay Chauhan · Data: public Amazon India search results, collected for learning purposes.")
