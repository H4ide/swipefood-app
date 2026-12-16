"""Fake data: simple version to check that basic things work, fast to test.

Temporary file: later replaced by the database version with the same functions.
  Catalog (home tab)        real Instacart data, read from CSV
  Users, orders, swipe      fake, made up from ids
One function per request (see schemas.py). Unknown id -> None, endpoint makes 404.
Each call reads what it needs from CSV, nothing is kept in memory.
"""

import csv
import os
from pathlib import Path

from app.schemas import (
    Aisle,
    Category,
    CategoryDetail,
    Layout,
    OrderDetail,
    OrderSummary,
    Page,
    Product,
    RecModel,
    SearchResult,
    User,
)

DATA_DIR = Path(os.environ.get("DATA_DIR", "/data"))  # CSV folder: ./data is mounted here in Docker
CATEGORIES_FILE = DATA_DIR / "departments.csv"
AISLES_FILE = DATA_DIR / "aisles.csv"
PRODUCTS_FILE = DATA_DIR / "products.csv"

# Instacart calls categories "departments": CSV column names. (or we call departments as a categories :) )
CATEGORY_ID = "department_id"
CATEGORY_NAME = "department"

PRICE = 1.0  # no prices in Instacart
PREVIEW_SIZE = 5  # products per aisle on the category page


# Helpers: reading CSV, no request of their own


def read_csv(path: Path) -> list[dict]:
    """Rows of a CSV file. Row = dict: column name -> value (text).

    aisles.csv -> [{"aisle_id": "1", "aisle": "prepared soups salads"}, ...]
    """
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_category_names() -> dict[int, str]:
    """Category id -> name.

    {1: "frozen", 2: "other", ...}
    """
    names = {}
    for row in read_csv(CATEGORIES_FILE):
        category_id = int(row[CATEGORY_ID])
        names[category_id] = row[CATEGORY_NAME]
    return names


def read_aisle_names() -> dict[int, str]:
    """Aisle id -> name.

    {1: "prepared soups salads", 2: "specialty cheeses", ...}
    """
    names = {}
    for row in read_csv(AISLES_FILE):
        aisle_id = int(row["aisle_id"])
        names[aisle_id] = row["aisle"]
    return names


def make_product(row: dict, category_names: dict, aisle_names: dict) -> Product:
    """One row of products.csv -> Product.

    Product(id=1, name="Chocolate Sandwich Cookies", category_id=19, category_name="snacks",
            aisle_id=61, aisle_name="cookies cakes", price=1.0)
    """
    category_id = int(row[CATEGORY_ID])
    aisle_id = int(row["aisle_id"])
    return Product(
        id=int(row["product_id"]),
        name=row["product_name"],
        category_id=category_id,
        category_name=category_names[category_id],
        aisle_id=aisle_id,
        aisle_name=aisle_names[aisle_id],
        price=PRICE,
    )


# Home tab: real catalog (CSV now, database later)


def categories() -> list[Category]:
    """/api/categories -> home: all 21 categories."""
    result = []
    for category_id, name in read_category_names().items():
        result.append(Category(id=category_id, name=name))
    return result


def category_detail(category_id: int) -> CategoryDetail | None:
    """/api/categories/{id} -> category page: its aisles sorted by ids, first 5 products each."""
    category_names = read_category_names()
    if category_id not in category_names:
        return None
    aisle_names = read_aisle_names()

    first_products = {}  # aisle id -> first products of this aisle, in CSV order
    for row in read_csv(PRODUCTS_FILE):
        if int(row[CATEGORY_ID]) != category_id:
            continue  # product of another category
        aisle_id = int(row["aisle_id"])
        if aisle_id not in first_products:
            first_products[aisle_id] = []
        if len(first_products[aisle_id]) < PREVIEW_SIZE:
            first_products[aisle_id].append(make_product(row, category_names, aisle_names))

    aisles = []
    for aisle_id in sorted(first_products):  # aisles by id
        aisles.append(Aisle(id=aisle_id, name=aisle_names[aisle_id], products=first_products[aisle_id]))

    category = Category(id=category_id, name=category_names[category_id])
    return CategoryDetail(category=category, aisles=aisles)


def aisle_products(aisle_id: int, offset: int, limit: int) -> Page[Product] | None:
    """/api/aisles/{id}/products?offset&limit -> show all: products of one aisle, by parts."""
    aisle_names = read_aisle_names()
    if aisle_id not in aisle_names:
        return None
    category_names = read_category_names()

    found = []  # all products of this aisle, in CSV order
    for row in read_csv(PRODUCTS_FILE):
        if int(row["aisle_id"]) == aisle_id:
            found.append(make_product(row, category_names, aisle_names))

    part = found[offset : offset + limit]  # skip offset, take limit
    return Page[Product](items=part, total=len(found), offset=offset, limit=limit)


def product(product_id: int) -> Product | None:
    """/api/products/{id} -> product page."""
    category_names = read_category_names()
    aisle_names = read_aisle_names()
    for row in read_csv(PRODUCTS_FILE):
        if int(row["product_id"]) == product_id:
            return make_product(row, category_names, aisle_names)
    return None


def search(q: str, offset: int, limit: int) -> SearchResult:
    """/api/search?q&offset&limit -> search: categories and products with q in the name."""
    raise NotImplementedError


# Users and orders: fake (real Instacart history from the database later)


def user(user_id: int) -> User | None:
    """/api/users/{id} -> account: any id 1..206209 exists."""
    raise NotImplementedError


def users(query: str, offset: int, limit: int) -> Page[User]:
    """/api/users?query&offset&limit -> choose user: ids starting with query."""
    raise NotImplementedError


def orders(user_id: int, offset: int, limit: int) -> Page[OrderSummary] | None:
    """/api/users/{id}/orders?offset&limit -> orders: newest first, by parts."""
    raise NotImplementedError


def order(user_id: int, number: int) -> OrderDetail | None:
    """/api/users/{id}/orders/{number} -> order page."""
    raise NotImplementedError


# Swipe: fake models (real recommendation models later)


def rec_models() -> list[RecModel]:
    """/api/rec-models -> choose model: first (default), random."""
    raise NotImplementedError


def layout(user_id: int, model_id: str) -> Layout | None:
    """/api/users/{id}/recommendations?model= -> swipe: 21 categories, 10 cards each."""
    raise NotImplementedError
