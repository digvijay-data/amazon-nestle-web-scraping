import pytest

from nestle_scraper.pack import parse_pack, price_per_100


@pytest.mark.parametrize("title,amount,unit,count", [
    ("Nestlé Nestum Baby Cereal, Rice, 325g | Processed cereal", 325, "g", 1),
    ("Purina Supercoat, Dry Food for Adult Dogs, Chicken, 2.5kg Pack", 2500, "g", 1),
    ("Purina Pro Plan Adult Dog Food (3 Kg)", 3000, "g", 1),
    ("Nestle Kitkat Chocolate Bar - Wafer Cocoa, 13.2g", 13.2, "g", 1),
    ("Nestle Cream Original Flavor, 5.64 oz ℮ 160 g", 160, "g", 1),            # metric wins over oz
    ("Nestle KitKat 4 Finger Chocolate, 4 X 41 g", 164, "g", 4),
    ("KitKat Chunky, Multipack 24 X 40g (From Netherlands)", 960, "g", 24),
    ("PRESTIGE - Hyper Peanuts Wafer Bar (56g x 25pcs) By COUGAR", 1400, "g", 25),
    ("KitKat Chunky Bar, Each 40g X Pack Of 5 (Product Of UK)", 200, "g", 5),
    ("Nestlé Prenan Powder 400g (Pack of 2)", 800, "g", 2),
    ("KitKat Chocolate Drink, Canned Beverage, Pack of 4 X 220ml", 880, "ml", 4),
    ("KitKat Chocolate Drink, 220mL X Pack of 3, (Product Of Malaysia)", 660, "ml", 3),
    ("Fancy Feast Pate Wet Cat Food - (24) 3 oz. Pull-Top Cans", 2041.2, "g", 24),
    ("Nerds Candy, Travel Pack, 46g, 3 Count, Product of USA", 138, "g", 3),
    ("KitKat Premix, 10 Sticks X 32g Each, BY FEBORA FOODS, 320G", 320, "g", 1),
    # the description after "|" mentions another variant: the title head decides
    ("Nestlé LACTOGEN PRO 3, 400g | Follow-Up Formula, 1.2kg Large Pack with 3x400g pouches", 400, "g", 1),
])
def test_parse_pack(title, amount, unit, count):
    assert parse_pack(title) == (amount, unit, count)


@pytest.mark.parametrize("title", ["CERELAC", "Nestlé", "Valentine Chocolate Hamper | 81168", ""])
def test_no_size(title):
    assert parse_pack(title) == (None, None, 1)


def test_price_per_100():
    assert price_per_100(675, 2000) == 33.75
    assert price_per_100(99, None) is None
    assert price_per_100(float("nan"), 100) is None
