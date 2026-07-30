import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# Page Configuration
# -------------------------
st.set_page_config(
    page_title="Amazon Nestlé Product Dashboard",
    page_icon="📊",
    layout="wide"
)

# -------------------------
# Load Dataset
# -------------------------
df = pd.read_csv("amazon_nestle_products.csv")

# -------------------------
# Sidebar Filters
# -------------------------
st.sidebar.header("Filters")

min_price = int(df["Price"].min())
max_price = int(df["Price"].max())

price_range = st.sidebar.slider(
    "Select Price Range",
    min_price,
    max_price,
    (min_price, max_price)
)

filtered_df = df[
    (df["Price"] >= price_range[0]) &
    (df["Price"] <= price_range[1])
].copy()

# Product ID
filtered_df.insert(0, "Product ID", range(1, len(filtered_df)+1))

# -------------------------
# Title
# -------------------------
st.title("📊 Amazon Nestlé Product Dashboard")

st.write(
    "Interactive dashboard for Amazon Nestlé product analysis."
)

st.info(
    "This dashboard analyzes Amazon Nestlé products using Web Scraping, Data Cleaning, EDA and Streamlit."
)

# -------------------------
# KPI Cards
# -------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("📦 Total Products", len(filtered_df))
col2.metric("💰 Average Price", f"₹{filtered_df['Price'].mean():.2f}")
col3.metric("⭐ Average Rating", f"{filtered_df['Rating'].mean():.2f}")
col4.metric("🔥 Highest Price", f"₹{filtered_df['Price'].max()}")

st.divider()

# -------------------------
# Dataset
# -------------------------
st.subheader("Dataset Preview")
st.data_editor(
    filtered_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Product ID": st.column_config.NumberColumn(
            "ID",
            width="small"
        )
    },
    disabled=True
)

# -------------------------
# Charts
# -------------------------
left, right = st.columns(2)

with left:
    st.subheader("📈 Price Distribution")

    fig, ax = plt.subplots(figsize=(6,4))
    ax.hist(filtered_df["Price"], bins=20)
    ax.set_xlabel("Price")
    ax.set_ylabel("Products")
    st.pyplot(fig)

with right:
    st.subheader("⭐ Rating Distribution")

    fig, ax = plt.subplots(figsize=(6,4))
    ax.hist(filtered_df["Rating"], bins=10)
    ax.set_xlabel("Rating")
    ax.set_ylabel("Products")
    st.pyplot(fig)

# -------------------------
# Top 10 Expensive
# -------------------------
st.subheader("💰 Top 10 Most Expensive Products")

top10 = filtered_df.sort_values(
    by="Price",
    ascending=False
).head(10)

fig, ax = plt.subplots(figsize=(10,5))

ax.barh(top10["Name"], top10["Price"])

ax.set_xlabel("Price")

st.pyplot(fig)

# -------------------------
# Search
# -------------------------
st.subheader("🔍 Search Product")

search = st.text_input("Enter Product Name")

if search:
    result = df[df["Name"].str.contains(search, case=False)]
    result = result.copy()
    result.insert(0, "Product ID", range(1, len(result)+1))

    st.dataframe(
        result,
        use_container_width=True,
        hide_index=True
    )

# -------------------------
# Download Button
# -------------------------
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download Dataset",
    csv,
    "amazon_nestle_products.csv",
    "text/csv"
)

# -------------------------
# Footer
# -------------------------
st.markdown("---")
st.caption("Created by Digvijay Chauhan | Data Science Portfolio Project")
