from pathlib import Path

import pandas as pd

from nestle_scraper.analysis import category_summary, kpis, price_rating_correlation, value_picks

ROOT = Path(__file__).resolve().parents[1]
DF = pd.read_csv(ROOT / "data/processed/products_clean.csv")


def test_kpis():
    k = kpis(DF)
    assert k["listings"] == 189
    assert 4.0 < k["avg_rating"] < 4.6  # was 3.26 when missing ratings counted as 0
    assert 0.7 < k["rated_share"] < 0.8


def test_category_summary_covers_all_rows():
    s = category_summary(DF)
    assert s["listings"].sum() == len(DF)
    assert s.index[0] == "Pet care"


def test_value_picks_are_rated_and_have_real_titles():
    picks = value_picks(DF)
    assert len(picks) <= 10 and (picks["rating"] >= 4.3).all()
    assert not picks["title_is_brand_only"].any()


def test_correlation_is_weak():
    assert abs(price_rating_correlation(DF)) < 0.3


def test_streamlit_app_runs():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    assert at.metric[0].value == "189"
    at.sidebar.text_input[0].input("kitkat").run()
    assert not at.exception
    assert int(at.metric[0].value) < 30
    assert len(at.tabs) == 5


def test_brand_share_sums_to_listing_share():
    from nestle_scraper.analysis import brand_share

    b = brand_share(DF, n=100)
    assert abs(b["share"].sum() - 1) < 0.01
    assert b.index[0] == "Purina"


def test_unit_prices_and_bulk_savings():
    from nestle_scraper.analysis import bulk_savings, cheapest_per_100, unit_price_summary

    ups = unit_price_summary(DF)
    pet = ups[(ups["category"] == "Pet care") & (ups["pack_unit"] == "g")].iloc[0]
    assert 20 < pet["median_per_100"] < 50
    bulk = bulk_savings(DF)
    supercoat = bulk[bulk["brand"] == "Purina Supercoat"].iloc[0]
    assert supercoat["big_pack"] == 20000 and supercoat["saving"] > 0.3
    # different products of one brand (KitKat bars vs drinks) are never compared
    assert "KitKat" not in set(bulk["brand"])
    cheap = cheapest_per_100(DF)
    assert "Gift hampers" not in set(cheap["category"])


def test_data_quality_report():
    from nestle_scraper.analysis import data_quality

    q = data_quality(DF)
    assert q["listings"] == 189
    assert 0.3 < q["full_title"] < 0.4
    assert q["pack_size_known_of_full_titles"] > 0.85
