# 🛒 Amazon Nestlé Products: Web Scraping & Data Analysis

**Scrapes Nestlé product listings from Amazon India search results, cleans and categorises them, and explores prices, ratings and brands in an interactive Streamlit dashboard.**

An end-to-end data pipeline: polite fetching → HTML parsing → cleaning and enrichment → analysis → dashboard. The parser, cleaner and analysis are tested on saved HTML and on the real July 2026 snapshot, so the project runs and is verifiable without hitting Amazon.

![Tests](https://img.shields.io/badge/tests-57%20passing-brightgreen) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![BeautifulSoup](https://img.shields.io/badge/scraping-requests%20%2B%20BeautifulSoup-4B8BBE) ![pandas](https://img.shields.io/badge/data-pandas-150458) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

[Problem](#the-problem) · [Solution](#how-it-works) · [Tech stack](#tech-stack) · [Results](#results--insights) · [Price per 100 g](#price-per-100-g-whats-new-in-v2) · [Data quality fixes](#data-quality-fixes) · [Architecture](#architecture) · [Run it](#quick-start)

![Dashboard: listings by category and top brands](docs/images/dashboard_categories.png)

<details>
<summary>▶️ <b>Watch a short demo</b> (categories & brand share → price & rating → price per 100 g → value picks → search "kitkat")</summary>

![Animated demo](docs/images/demo.gif)

</details>

---

## The problem

Brand, category and pricing teams (and sellers) want to know how a company's products actually appear on a marketplace: which categories dominate search, at what prices, how they are rated, and how many listings are from resellers or hampers rather than the brand itself. Amazon doesn't offer this as a download, so the data has to be collected from public search pages and cleaned before it can be trusted.

## How it works

1. **Fetch** (`nestle_scraper/fetch.py`): a `requests` session with a browser-like header, HTTP retry with back-off, a 3-second delay between pages, and detection of Amazon's robot-check page.
2. **Parse** (`parser.py`): BeautifulSoup extracts ASIN, product title, brand line, current price (not the struck-through MRP), rating, review count, sponsored flag and product URL from each result.
3. **Clean & enrich** (`clean.py`): ₹ prices to numbers, ratings to 0-5 with *missing kept as missing*, duplicate listings removed, every listing mapped to a **brand** and one of 10 **categories** (Pet care, Infant & toddler nutrition, Coffee & beverages, Noodles & cooking, Chocolate & confectionery, Health science, Dairy & whiteners, Gift hampers, Other brands / resellers, Nestlé unspecified), and a price band.
4. **Pack size** (`pack.py`): the size is read from the title (`400g`, `2.5kg`, `4 X 41 g`, `56g x 25pcs`, `400g (Pack of 2)`, `(24) 3 oz`, `220mL X Pack of 3`...) to get **₹ per 100 g** (or per 100 ml), the only fair way to compare a 13 g bar with a 960 g multipack.
5. **Analyse** (`analysis.py`): KPIs, category summary, brand share, price-rating correlation, unit prices, bulk-pack savings, best-value picks and a data-completeness report.
6. **Explore** (`app.py`): Streamlit dashboard with category, price, rating and text filters, five tabs and a CSV download.

## Tech stack

| Layer | Tools |
|---|---|
| Scraping | requests (retry/back-off), BeautifulSoup 4 |
| Data | pandas, NumPy |
| Visuals | Streamlit, Altair (interactive), matplotlib (README charts) |
| Quality | pytest (57 tests: parser on fixture HTML, 20 pack-size formats, cleaning, analysis, Streamlit `AppTest`), ruff, GitHub Actions |

## Results & insights

From the July 2026 snapshot of 5 search pages for "nestle food": **234 scraped rows → 189 unique listings, 29 brands, median price ₹580, average rating 4.38★ (77% of listings rated).**

![Categories](docs/images/categories.png)

| Category | Listings | Median price | Avg rating |
|---|---|---|---|
| Pet care (Purina, Supercoat, Friskies...) | 57 | ₹918 | 4.41 |
| Nestlé, product not named in the listing | 29 | ₹479 | 4.40 |
| Infant & toddler nutrition (Cerelac, NAN, Lactogen...) | 28 | ₹388 | 4.38 |
| Other brands / resellers | 21 | ₹311 | 4.30 |
| Chocolate & confectionery (KitKat, Quality Street...) | 19 | ₹749 | 4.34 |
| Coffee & beverages (Nescafé, Nesquik...) | 10 | ₹772 | 4.40 |
| Noodles & cooking (Maggi) | 9 | ₹99 | 4.36 |
| Gift hampers (resellers) | 6 | ₹504 | not rated |
| Health science (Resource) | 6 | ₹1,081 | 4.32 |
| Dairy & whiteners (Everyday, Milkmaid) | 4 | ₹131 | 4.35 |

**What the data says**

- **Pet care leads the search results**, not food for people: Purina alone is 42 of 189 listings, because large dry-food packs rank well for "nestle food".
- **About 1 in 7 listings isn't really Nestlé**: other brands (Horlicks, Slurrp Farm, Prestige wafers...) and Valentine's gift hampers that use the Nestlé name. A brand team would want to watch these.
- **Price doesn't buy a better rating**: Spearman correlation between price and rating is only +0.20; almost everything sits between 4.2★ and 4.6★ whatever the price.
- **Maggi and dairy are the cheapest entry points** (median ₹99 and ₹131); health science and pet care are the premium end.

![Price vs rating](docs/images/price_vs_rating.png)

## Price per 100 g (what's new in v2)

List prices compare a ₹99 single bar with a ₹3,778 box of 24, so v2 reads the pack size from every title and computes **₹ per 100 g** (per 100 ml for drinks). The size is found for **59 of the 66 listings with a full title (89%)**; the rest are gift hampers or titles with no size. Brand-only titles from the old snapshot can't be sized.

![Price per 100 g by category](docs/images/price_per_100g.png)

| Category | Listings with size | Median ₹ / 100 g | Range |
|---|---|---|---|
| Pet care | 14 | ₹33 | ₹20 - ₹2,086 |
| Dairy & whiteners | 3 | ₹47 | ₹35 - ₹65 |
| Infant & toddler nutrition | 12 | ₹112 | ₹54 - ₹230 |
| Health science | 3 | ₹266 | ₹210 - ₹275 |
| Chocolate & confectionery | 14 | ₹355 | ₹160 - ₹908 |

**What it adds**

- **Big packs really are cheaper, by a lot**: the same Purina Supercoat Adult dry food costs **₹19.5 / 100 g in the 20 kg pack vs ₹33.8 in the 2 kg pack (42% less)**; Friskies Kitten Discoveries is 18% cheaper per 100 g in 3 × 1 kg than in 2 × 400 g. Only the same product in two sizes is compared (same brand, ≥ 60% shared title words, same variant such as adult/puppy).
- **Imported chocolate is the premium**: KitKat bars imported from the UK and Japan cost ₹340-910 per 100 g, against ₹160 for the KitKat Delight bar sold in India.
- **Within infant formula, the price gap is 4×**: Nestogen at ₹66 / 100 g vs NAN Excellapro at ₹221-230 / 100 g.
- **Brand share**: Purina 22% of listings, unnamed Nestlé 15%, KitKat 8.5%, Maggi and Cerelac 5% each (dashboard tab *Categories & brands*).
- **Data completeness** is shown in the dashboard (full title 35%, rated 77%, pack size 31%), so every chart can be read with the right caveat.

![Dashboard: price per 100 g tab](docs/images/dashboard_unit_price.png)

## Data quality fixes

The first version of this project produced misleading numbers. Fixing them is part of the work:

| Issue in v1 | Effect | Fix |
|---|---|---|
| Missing ratings were filled with **0** | Average rating shown as **3.26★** instead of 4.38★; 60 products looked terribly rated | Missing stays missing (`NaN`); "rated share" is reported separately |
| Parser read only the first `<h2>`, which for many results is the **brand line** ("PURINA"), not the title | 123 of 189 listings have only a brand as their name, so "top products" charts showed "PURINA" many times | Parser now takes the longest heading as the title and the shorter one as the brand (tested on fixture HTML with both layouts) |
| 34 exact duplicate rows (same product on several pages) | Inflated counts | De-duplicated by ASIN, or title + price for the old snapshot |
| Price parsing removed every `.` | Would turn ₹12.50 into 1250 | Proper ₹ number parsing |

![Rating fix: before and after](docs/images/rating_fix.png)

> The committed snapshot was collected with v1, so 123 listings still have only a brand name; they are flagged with `title_is_brand_only` and excluded from "value picks". Running the scraper again with the fixed parser collects full titles, ASINs, review counts and URLs.

## Screenshots

| Price & rating | Value picks |
|---|---|
| ![Price](docs/images/dashboard_price_rating.png) | ![Value](docs/images/dashboard_value_picks.png) |
| **Price vs rating** | **Search: "kitkat"** |
| ![Scatter](docs/images/dashboard_price_vs_rating.png) | ![Search](docs/images/dashboard_search_kitkat.png) |

## Architecture

![Pipeline](docs/images/architecture.png)

## Project structure

```text
amazon-nestle-web-scraping/
├── app.py                        # Streamlit dashboard
├── nestle_scraper/
│   ├── fetch.py                  # polite HTTP fetching
│   ├── parser.py                 # HTML → records
│   ├── clean.py                  # cleaning, de-duplication, brand/category, price bands
│   ├── pack.py                   # pack size from the title -> ₹ per 100 g
│   ├── analysis.py               # KPIs, brand share, unit prices, bulk savings, data quality
│   └── pipeline.py               # CLI: scrape / clean
├── data/
│   ├── raw/amazon_nestle_products_2026-07.csv   # original snapshot, untouched
│   └── processed/products_clean.csv             # cleaned, used by the dashboard
├── scripts/make_charts.py        # README charts
├── tests/                        # pytest + fixtures/search_page.html
└── .github/workflows/ci.yml
```

## Quick start

```bash
git clone https://github.com/digvijay-data/amazon-nestle-web-scraping.git
cd amazon-nestle-web-scraping
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py                                 # dashboard on the committed data
```

Re-clean the snapshot, or collect fresh data:

```bash
python -m nestle_scraper.pipeline clean                    # raw snapshot → processed CSV
python -m nestle_scraper.pipeline scrape --pages 5         # live scrape (see note below), then clean
python scripts/make_charts.py                              # redraw README charts
```

Tests: `pip install -r requirements-dev.txt && pytest -q`

**Deploy**: on [share.streamlit.io](https://share.streamlit.io) choose this repo and `app.py`; no secrets are needed.

## Responsible scraping

This is a learning project. Scrape small amounts, keep the delay between requests, respect Amazon's terms of use and robots.txt, and don't republish the data commercially. If Amazon shows a robot check, the scraper stops with a clear error instead of retrying aggressively. For production use, Amazon's official Product Advertising API is the right source.

## Future improvements

- Scheduled scrapes to track price changes over time.
- Scrape product pages for the pack size of brand-only listings.
- Review-weighted ratings once a fresh scrape collects review counts.
- Review text sentiment for top products.

## Author

**Digvijay Chauhan** · [GitHub @digvijay-data](https://github.com/digvijay-data) · [LinkedIn](https://www.linkedin.com/in/digvijaychauhan219)

Licensed under the [MIT License](LICENSE).
