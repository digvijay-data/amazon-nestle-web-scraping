"""Pack size from a product title -> total grams or millilitres, for a fair price per 100 g.

Amazon titles state size in many ways; all of these are handled:
  "400g"  "2.5kg Pack"  "(3 Kg)"  "13.2g"  "5.64 oz ℮ 160 g" (metric wins)
  "4 X 41 g"  "Multipack 24 X 40g"  "56g x 25pcs"  "Each 40g X Pack Of 5"
  "400g (Pack of 2)"  "Pack of 4 X 220ml"  "220mL X Pack of 3"  "(24) 3 oz. Cans"
  "1.2kg Large Pack with 3x400g" (largest total wins)
Only the part of the title before the first "|" is used when it states a size: the rest is
the bullet-point description, which can mention other variants.
"""

from __future__ import annotations

import re

# unit -> (base unit, factor)
UNITS = {"g": ("g", 1), "gm": ("g", 1), "gms": ("g", 1), "gram": ("g", 1), "grams": ("g", 1),
         "kg": ("g", 1000), "kgs": ("g", 1000), "ml": ("ml", 1), "l": ("ml", 1000), "ltr": ("ml", 1000),
         "litre": ("ml", 1000), "liter": ("ml", 1000), "oz": ("g", 28.3495)}
NUM = r"(\d+(?:\.\d+)?)"
UNIT = r"(kgs?|gms?|grams?|g|ml|ltr|litre|liter|l|oz)\.?(?![a-z])"
QTY = rf"{NUM}\s*{UNIT}"


def _amount(number: str, unit: str) -> tuple[float, str]:
    base, factor = UNITS[unit.lower()]
    return float(number) * factor, base


def parse_pack(title: str) -> tuple[float | None, str | None, int]:
    """(total amount, 'g' or 'ml', number of units) or (None, None, 1) if no size is stated."""
    t = str(title or "").lower().replace("×", "x")
    head = t.split("|")[0]
    if re.search(rf"(?<![\d.]){QTY}", head):
        t = head  # text after "|" is the product description, which may mention other pack sizes
    sizes = [(m, *_amount(m.group(1), m.group(2))) for m in re.finditer(rf"(?<![\d.]){QTY}", t)]
    if not sizes:
        return None, None, 1
    metric = [s for s in sizes if not re.search(r"oz", s[0].group(2))]
    if metric:
        sizes = metric  # "5.64 oz ℮ 160 g": trust the metric figure
    candidates = []  # (total, unit, count)
    for m, amount, unit in sizes:
        before, after = t[max(0, m.start() - 25): m.start()], t[m.end(): m.end() + 30]
        count = 1
        if c := re.search(r"(\d+)\s*x\s*(?:pack of\s*)?$", before):           # "4 x 41 g"
            count = int(c.group(1))
        elif c := re.search(r"^\s*(?:each\s*)?x\s*(?:pack of\s*)?(\d+)", after):  # "56g x 25pcs"
            count = int(c.group(1))
        elif c := re.search(r"\(\s*(?:pack of\s*)?(\d+)\s*(?:pack)?\s*\)\s*$", before):  # "(24) 3 oz"
            count = int(c.group(1))
        elif c := re.search(r"^[^|]*?\(\s*pack of\s*(\d+)\s*\)", after):           # "400g (pack of 2)"
            count = int(c.group(1))
        candidates.append((amount * count, unit, count))
    if not any(c[2] > 1 for c in candidates):
        if p := re.search(r"\(\s*(?:pack of\s*)?(\d+)\s*(?:pack|count)?\s*\)|(\d+)\s*count\b", t):
            n = int(p.group(1) or p.group(2))
            candidates = [(a * n, u, n) for a, u, _ in candidates]
    total, unit, count = max(candidates, key=lambda c: c[0])
    return round(total, 1), unit, count


def price_per_100(price: float, amount: float | None) -> float | None:
    if not amount or amount <= 0 or price != price:
        return None
    return round(price / amount * 100, 2)
