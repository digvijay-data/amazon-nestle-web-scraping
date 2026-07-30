import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    """Load the scraped dataset."""
    return pd.read_csv(file_path)


def dataset_overview(df):
    """Display basic information about the dataset."""

    print("\n===== Dataset Preview =====")
    print(df.head())

    print("\n===== Dataset Information =====")
    print(df.info())

    print("\n===== Column Names =====")
    print(df.columns)


def basic_statistics(df):
    """Display summary statistics."""

    print("\n===== Basic Statistics =====")

    print("Total Products:", len(df))
    print("Average Price:", round(df["Price"].mean(), 2))
    print("Average Rating:", round(df["Rating"].mean(), 2))
    print("Highest Price:", df["Price"].max())
    print("Lowest Price:", df["Price"].min())
    print("Highest Rating:", df["Rating"].max())
    print("Lowest Rating:", df["Rating"].min())


def top_products(df):
    """Display top products."""

    print("\n===== Top 10 Most Expensive Products =====")
    print(
        df.sort_values(by="Price", ascending=False)[
            ["Name", "Price", "Rating"]
        ].head(10)
    )

    print("\n===== Top 10 Highest Rated Products =====")
    print(
        df.sort_values(by="Rating", ascending=False)[
            ["Name", "Price", "Rating"]
        ].head(10)
    )


def visualize_data(df):
    """Generate charts."""

    # Price Distribution
    plt.figure(figsize=(8, 5))
    plt.hist(df["Price"], bins=20)
    plt.title("Price Distribution of Nestle Products")
    plt.xlabel("Price (₹)")
    plt.ylabel("Number of Products")
    plt.savefig("price_distribution.png", dpi=300, bbox_inches="tight")
    plt.show()

    # Rating Distribution
    plt.figure(figsize=(8, 5))
    plt.hist(df["Rating"], bins=10)
    plt.title("Rating Distribution")
    plt.xlabel("Rating")
    plt.ylabel("Number of Products")
    plt.savefig("rating_distribution.png", dpi=300, bbox_inches="tight")
    plt.show()

    # Top 10 Expensive Products
    top_price = df.sort_values(by="Price", ascending=False).head(10)

    plt.figure(figsize=(10, 6))
    plt.barh(top_price["Name"], top_price["Price"])
    plt.title("Top 10 Most Expensive Products")
    plt.xlabel("Price (₹)")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

    # Price vs Rating
    plt.figure(figsize=(8, 5))
    plt.scatter(df["Price"], df["Rating"])
    plt.title("Price vs Rating")
    plt.xlabel("Price (₹)")
    plt.ylabel("Rating")
    plt.show()


def main():

    df = load_data("amazon_nestle_products.csv")

    dataset_overview(df)

    basic_statistics(df)

    top_products(df)

    visualize_data(df)


if __name__ == "__main__":
    main()