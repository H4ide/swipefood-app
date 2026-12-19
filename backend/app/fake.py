"""Fake data: simple version to check that basic things work, fast to test.

Temporary file: later replaced by the database version with the same functions.
  Catalog (home tab)        real Instacart data, read from CSV
  Users, orders, swipe      fake, made up from ids
Order in the file: constants, helpers, then one function per request (see schemas.py).
Swipe models are in fake_models.py.
Unknown id -> None, endpoint makes 404.
Each call reads what it needs from CSV, nothing is kept in memory.
"""

import csv
import os
import random
from pathlib import Path

from app.fake_models import DEFAULT_MODEL, MODELS
from app.schemas import (
    Aisle,
    Category,
    CategoryDetail,
    Layout,
    LayoutCategory,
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

PRICE = 1.0  # no prices in Instacart
PREVIEW_SIZE = 5  # products per aisle on the category page
USER_COUNT = 206209  # users in Instacart, ids 1..206209


# Helpers: no request of their own


def read_csv(path: Path) -> list[dict]:
    """Read a CSV file: each line is a dict, whole file is list of dictionaries.

    First line of the file = column names, they are the keys of every dict.
    CSV has only text, so ids (columns ending with "_id") are made numbers here, once.
    example: aisles.csv -> [{"aisle_id": 1, "aisle": "prepared soups salads"}, ...]
    """
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for column in row:
                if column.endswith("_id"):
                    row[column] = int(row[column])  # "1" -> 1
            rows.append(row)
    return rows


def read_names(path: Path) -> dict[int, str]:
    """Read names by id. For files with two columns: id, name (categories, aisles).

    First column is the key, second column is the value.
    departments.csv -> {1: "frozen", 2: "other", ...}
    aisles.csv -> {1: "prepared soups salads", 2: "specialty cheeses", ...}
    """
    names = {}
    for row in read_csv(path):
        row_id, name = row.values()
        names[row_id] = name
    return names


def make_product(row: dict, category_names: dict, aisle_names: dict) -> Product:
    """Make a Product for the app from one row of products.csv.

    The row has only ids of the category and the aisle, their names are taken
    from the two dicts made by read_names.
    Product(id=1, name="Chocolate Sandwich Cookies", category_id=19, category_name="snacks",
            aisle_id=61, aisle_name="cookies cakes", price=1.0)
    """
    category_id = row[CATEGORY_ID]
    aisle_id = row["aisle_id"]
    return Product(
        id=row["product_id"],
        name=row["product_name"],
        category_id=category_id,
        category_name=category_names[category_id],
        aisle_id=aisle_id,
        aisle_name=aisle_names[aisle_id],
        price=PRICE,
    )


def order_rows(rows: list[dict], user_id: int, number: int) -> list[dict]:
    """Choose products of one order: 3-10 random rows of products.csv, no repeats.

    Orders are not saved anywhere. User id + order number start the random,
    so the same order has the same products every time.
    [{"product_id": 1, "product_name": "Chocolate Sandwich Cookies", ...}, ...]
    """
    rng = random.Random(f"{user_id}-{number}")  # same order -> always same products
    size = rng.randint(3, 10)
    return rng.sample(rows, size)


# Home tab: real catalog (CSV now, database later)


def categories() -> list[Category]:
    """/api/categories -> home: all 21 categories.

    Reads only the small file with names. Order as in the file: by id.
    """
    result = []
    for category_id, name in read_names(CATEGORIES_FILE).items():
        result.append(Category(id=category_id, name=name))
    return result


def category_detail(category_id: int) -> CategoryDetail | None:
    """/api/categories/{id} -> category page: its aisles sorted by ids, first 5 products each.

    Goes through all products once, skips other categories, puts the rest into
    their aisles. An aisle with 5 products takes no more.
    Unknown category -> None.
    """
    category_names = read_names(CATEGORIES_FILE)
    if category_id not in category_names:
        return None
    aisle_names = read_names(AISLES_FILE)

    first_products = {}  # aisle id -> first products of this aisle, in CSV order
    for row in read_csv(PRODUCTS_FILE):
        if row[CATEGORY_ID] != category_id:
            continue  # product of another category
        aisle_id = row["aisle_id"]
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
    """/api/aisles/{id}/products?offset&limit -> show all: products of one aisle, by parts.

    Collects all products of the aisle, then cuts out the part the app asked for.
    total = size of the whole list, so the app knows if there is more to load.
    Unknown aisle -> None.
    """
    aisle_names = read_names(AISLES_FILE)
    if aisle_id not in aisle_names:
        return None
    category_names = read_names(CATEGORIES_FILE)

    found = []  # all products of this aisle, in CSV order
    for row in read_csv(PRODUCTS_FILE):
        if row["aisle_id"] == aisle_id:
            found.append(make_product(row, category_names, aisle_names))

    part = found[offset : offset + limit]  # skip offset, take limit
    return Page[Product](items=part, total=len(found), offset=offset, limit=limit)


def product(product_id: int) -> Product | None:
    """/api/products/{id} -> product page.

    Goes through the products until the id is found. Unknown product -> None.
    """
    category_names = read_names(CATEGORIES_FILE)
    aisle_names = read_names(AISLES_FILE)
    for row in read_csv(PRODUCTS_FILE):
        if row["product_id"] == product_id:
            return make_product(row, category_names, aisle_names)
    return None


def search(q: str, offset: int, limit: int) -> SearchResult:
    """/api/search?q&offset&limit -> search: categories and products with q in the name.

    q can be anywhere in the name, upper/lower case does not matter.
    Categories are sent whole, products by parts.
    Nothing found -> empty lists, not None: it is not an error.
    """
    text = q.lower()  # upper/lower case does not matter

    found_categories = []
    for category in categories():
        if text in category.name.lower():
            found_categories.append(category)

    category_names = read_names(CATEGORIES_FILE)
    aisle_names = read_names(AISLES_FILE)
    found = []  # all products with this text, in CSV order
    for row in read_csv(PRODUCTS_FILE):
        if text in row["product_name"].lower():
            found.append(make_product(row, category_names, aisle_names))

    part = found[offset : offset + limit]
    page = Page[Product](items=part, total=len(found), offset=offset, limit=limit)
    return SearchResult(categories=found_categories, products=page)


# Users and orders: fake (real Instacart history from the database later)


def user(user_id: int) -> User | None:
    """/api/users/{id} -> account: any id 1..206209 exists.

    Number of orders is made up from the id: user 1 -> 5 orders, user 2 -> 6...
    Other ids -> None. Also used below to check that the user exists.
    """
    if user_id < 1 or user_id > USER_COUNT:
        return None
    total_orders = 4 + user_id % 97  # made up, 4..100 as in Instacart
    return User(id=user_id, total_orders=total_orders)


def users(query: int, offset: int, limit: int) -> Page[User]:
    """/api/users?query&offset&limit -> choose user: ids starting with query.

    Query is a number, but compared as text: 12 is the beginning of 120.
    First finds all ids, then makes User only for the part.
    Nothing found -> empty list.
    """
    start = str(query)
    found_ids = []  # 12 -> 12, 120, 121...
    for user_id in range(1, USER_COUNT + 1):
        if str(user_id).startswith(start):
            found_ids.append(user_id)

    part = []
    for user_id in found_ids[offset : offset + limit]:
        part.append(user(user_id))
    return Page[User](items=part, total=len(found_ids), offset=offset, limit=limit)


def orders(user_id: int, offset: int, limit: int) -> Page[OrderSummary] | None:
    """/api/users/{id}/orders?offset&limit -> orders: newest first, by parts.

    Order numbers go from the last to 1. Products are chosen only for the orders
    of this part, the list needs their count, price and first two products.
    Unknown user -> None.
    """
    owner = user(user_id)
    if owner is None:
        return None
    rows = read_csv(PRODUCTS_FILE)
    category_names = read_names(CATEGORIES_FILE)
    aisle_names = read_names(AISLES_FILE)

    numbers = list(range(owner.total_orders, 0, -1))  # newest first: 5, 4, 3, 2, 1
    part = []
    for number in numbers[offset : offset + limit]:
        order_products = order_rows(rows, user_id, number)
        preview = []
        for row in order_products[:2]:
            preview.append(make_product(row, category_names, aisle_names))
        part.append(
            OrderSummary(
                number=number,
                item_count=len(order_products),
                total_price=len(order_products) * PRICE,
                preview=preview,
            )
        )
    return Page[OrderSummary](items=part, total=len(numbers), offset=offset, limit=limit)


def order(user_id: int, number: int) -> OrderDetail | None:
    """/api/users/{id}/orders/{number} -> order page.

    Same products as in the orders list: both take them from order_rows.
    Unknown user or order number -> None.
    """
    owner = user(user_id)
    if owner is None:
        return None
    if number < 1 or number > owner.total_orders:
        return None
    category_names = read_names(CATEGORIES_FILE)
    aisle_names = read_names(AISLES_FILE)

    items = []
    for row in order_rows(read_csv(PRODUCTS_FILE), user_id, number):
        items.append(make_product(row, category_names, aisle_names))
    return OrderDetail(number=number, total_price=len(items) * PRICE, items=items)


# Swipe: fake models from fake_models.py (real recommendation models later)


def rec_models() -> list[RecModel]:
    """/api/rec-models -> choose model, one of them is default.

    Takes the models from MODELS, without their functions: the app needs only texts.
    """
    result = []
    for model_id, model in MODELS.items():
        result.append(
            RecModel(
                id=model_id,
                name=model["name"],
                description=model["description"],
                is_default=(model_id == DEFAULT_MODEL)
            )
        )
    return result


def layout(user_id: int, model_id: str) -> Layout | None:
    """/api/users/{id}/recommendations?model= -> swipe: 21 categories, 10 cards each.

    Splits all products by category, gives them to the function of the model,
    makes cards from what it has chosen. How a model chooses: see fake_models.py.
    Unknown user or model -> None.
    """
    if user(user_id) is None:
        return None
    if model_id not in MODELS:
        return None  # unknown model
    category_names = read_names(CATEGORIES_FILE)
    aisle_names = read_names(AISLES_FILE)

    category_rows = {}  # category id -> all its rows of products.csv
    for category_id in category_names:
        category_rows[category_id] = []
    for row in read_csv(PRODUCTS_FILE):
        category_id = row[CATEGORY_ID]
        category_rows[category_id].append(row)

    choose_cards = MODELS[model_id]["function"]
    chosen = choose_cards(user_id, category_rows)

    result = []
    for category_id, rows in chosen.items():  # order is chosen by the model
        cards = []
        for row in rows:
            cards.append(make_product(row, category_names, aisle_names))
        category = Category(id=category_id, name=category_names[category_id])
        result.append(LayoutCategory(category=category, products=cards))
    return Layout(categories=result)
