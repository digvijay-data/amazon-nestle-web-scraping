import requests
from bs4 import BeautifulSoup
import pandas as pd


# Request headers
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/114.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}


def scrape_products():
    """Scrape Nestle food products from Amazon."""

    products = []

    # Scrape first 5 pages
    for page_num in range(1, 6):

        url = f"https://www.amazon.in/s?k=nestle+food&page={page_num}"

        response = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(response.content, "html.parser")

        items = soup.find_all("div", {"data-component-type": "s-search-result"})

        for item in items:

            name = item.h2.text.strip() if item.h2 else None

            price = item.find("span", class_="a-price-whole")

            rating = item.find("span", class_="a-icon-alt")

            if name and price:

                products.append({
                    "Name": name,
                    "Price": price.text.strip(),
                    "Rating": rating.text.strip() if rating else None
                })

    return pd.DataFrame(products)


def clean_data(df):
    """Clean scraped dataset."""

    # Clean Price
    df["Price"] = (
        df["Price"]
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.extract(r"(\d+)")
        .astype(float)
    )

    # Clean Rating
    df["Rating"] = (
        df["Rating"]
        .str.extract(r"(\d+\.\d+)")
        .astype(float)
    )

    # Fill Missing Values
    df["Price"] = df["Price"].fillna(0).astype(int)
    df["Rating"] = df["Rating"].fillna(0)

    return df


def save_dataset(df):

    df.to_csv("amazon_nestle_products.csv", index=False)
    print("Dataset saved as amazon_nestle_products.csv")


def main():

    df = scrape_products()

    print(f"Total Products Scraped: {len(df)}")

    df = clean_data(df)

    save_dataset(df)

    print(df.head())


if __name__ == "__main__":
    main()