# psycopg connects python and postgres, can use *.sql files and views, we do not need to rewrite every existing table into python from sql
import psycopg
from psycopg.rows import dict_row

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

DATABASE = "host=postgres dbname=swipefood user=swipefood password=swipefood"

# Home tab


def categories() -> list[Category]:
    """/api/categories -> home: all 21 categories."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        rows = connection.execute("SELECT id, name FROM categories ORDER BY name").fetchall()

    result = []
    for row in rows:
        result.append(Category(id=row["id"], name=row["name"]))
    return result


def category_detail(category_id: int) -> CategoryDetail | None:
    """/api/categories/{id} -> category page: its aisles, first 5 products each. Unknown category -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        category = connection.execute(
            "SELECT id, name FROM categories WHERE id = %s", (category_id,)
        ).fetchone()
        if category is None:
            return None

        aisles = connection.execute(
            """SELECT DISTINCT aisle_id AS id, aisle_name AS name
            FROM full_products
            WHERE category_id = %s
            ORDER BY name""",
            (category_id,),
        ).fetchall()

        aisles_with_products  = []
        for row in aisles:
            aisle_rows = connection.execute(
                "SELECT * FROM full_products WHERE aisle_id = %s ORDER BY id LIMIT 5",
                (row["id"],),
            ).fetchall()

            aisles_with_products.append(Aisle(id=row["id"], name=row["name"], products=aisle_rows))
    return CategoryDetail(category=category, aisles=aisles_with_products)


def aisle_products(aisle_id: int, offset: int, limit: int) -> Page[Product] | None:
    """/api/aisles/{id}/products?offset&limit -> show all: products of one aisle, by parts. Unknown aisle -> None."""
    raise NotImplementedError


def product(product_id: int) -> Product | None:
    """/api/products/{id} -> product page. Unknown product -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        product = connection.execute(
            "SELECT * FROM full_products WHERE id = %s", (product_id,)
        ).fetchone()
    if product is None:
        return None
    return Product(**product)


def search(q: str, offset: int, limit: int) -> SearchResult:
    """/api/search?q&offset&limit -> search: categories and products with q in the name. Nothing found -> empty lists."""
    raise NotImplementedError


# Users and orders


def users(query: int, offset: int, limit: int) -> Page[User]:
    """/api/users?query&offset&limit -> choose user: ids starting with query. Nothing found -> empty list."""
    raise NotImplementedError


def user(user_id: int) -> User | None:
    """/api/users/{id} -> account. Unknown user -> None."""
    raise NotImplementedError


def orders(user_id: int, offset: int, limit: int) -> Page[OrderSummary] | None:
    """/api/users/{id}/orders?offset&limit -> orders: newest first, by parts. Unknown user -> None."""
    raise NotImplementedError


def order(user_id: int, number: int) -> OrderDetail | None:
    """/api/users/{id}/orders/{number} -> order page. Unknown user or order number -> None."""
    raise NotImplementedError


# Swipe


def rec_models() -> list[RecModel]:
    """/api/rec-models -> choose model, one of them is default."""
    raise NotImplementedError


def layout(user_id: int, model_id: str) -> Layout | None:
    """/api/users/{id}/recommendations?model= -> swipe: 21 categories, 10 cards each. Unknown user or model -> None."""
    raise NotImplementedError
