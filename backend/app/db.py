# psycopg connects python and postgres, can use *.sql files and views, we do not need to rewrite every existing table into python from sql
import psycopg
from psycopg.rows import dict_row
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
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        total = connection.execute(
            "SELECT count(*) AS total FROM products WHERE aisle_id = %s", (aisle_id,)
        ).fetchone()["total"]
        if total == 0:
            return None
        products = connection.execute(
            "SELECT * FROM full_products WHERE aisle_id = %s ORDER BY id OFFSET  %s LIMIT %s",
            (aisle_id, offset, limit),
        ).fetchall()
    return Page[Product](items=products, total=total, offset=offset, limit=limit)



def product(product_id: int) -> Product | None:
    """/api/products/{id} -> product page. Unknown product -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        product = connection.execute(
            "SELECT * FROM full_products WHERE id = %s", (product_id,)
        ).fetchone()
    if product is None:
        return None
    return Product(**product)


def search(q: str | None, offset: int, limit: int) -> SearchResult:
    """/api/search?q&offset&limit -> search: categories and products with q in the name. No q -> all. Nothing found -> empty lists."""
    q = q or ""  # every name contains ""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        categories = connection.execute("SELECT id, name FROM categories WHERE strpos(lower(name), lower(%s)) > 0 ORDER BY name",(q,),).fetchall()

        total = connection.execute(
            "SELECT count(*) AS total FROM products WHERE strpos(lower(name), lower(%s)) > 0", (q,)
        ).fetchone()["total"]
        products = []
        if total > 0:
            products = connection.execute("""SELECT * FROM full_products
                WHERE strpos(lower(name), lower(%s)) > 0 ORDER BY name  OFFSET %s LIMIT %s""",(q,offset,limit),).fetchall()
    return SearchResult(categories=categories,products=Page[Product](items=products, total=total, offset=offset, limit=limit))


# Users and orders


def users(query: int | None, offset: int, limit: int) -> Page[User]:
    """/api/users?query&offset&limit -> choose user: ids with query anywhere. No query -> all users. Nothing found -> empty list."""
    query = query or ""  # every id contains ""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        total = connection.execute(
            "SELECT count(*) AS total FROM users WHERE strpos(id::text, %s::text) > 0", (query,)
        ).fetchone()["total"]
        users_query = []
        if total > 0:
            users_query = connection.execute("""SELECT * FROM users
                WHERE strpos(id::text, %s::text) > 0 ORDER BY id  OFFSET %s LIMIT %s""",(query,offset,limit),).fetchall()
    return Page[User](items=users_query, total=total, offset=offset, limit=limit)


def user(user_id: int) -> User | None:
    """/api/users/{id} -> account. Unknown user -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        user = connection.execute(
            "SELECT *  FROM users WHERE id=%s", (user_id,)
        ).fetchone()
    if user==None:
        return None 
    return User(**user)



def orders(user_id: int, offset: int, limit: int) -> Page[OrderSummary] | None:
    """/api/users/{id}/orders?offset&limit -> orders: newest first, by parts. Unknown user -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        owner = user(user_id)
        if owner is None:
            return None
        user_orders_ids = connection.execute(
            """SELECT id, user_id, number FROM orders
            WHERE user_id = %s
            ORDER BY number DESC OFFSET  %s LIMIT %s""",
            (user_id, offset, limit),
        ).fetchall()
        result = []
        for row in user_orders_ids:
            products = connection.execute(
                """SELECT full_products.*
                FROM order_products
                JOIN full_products ON full_products.id = order_products.product_id
                WHERE order_products.order_id = %s
                ORDER BY full_products.id""",
                (row["id"],),
            ).fetchall()

            total_price = 0
            for product in products:
                total_price += product["price"]

            result.append(
                OrderSummary(
                    number=row["number"],
                    item_count=len(products),
                    total_price=total_price,
                    preview=products[:2],
                )
            )
    return Page[OrderSummary](items=result, total=owner.total_orders, offset=offset, limit=limit)


def order(user_id: int, number: int) -> OrderDetail | None:
    """/api/users/{id}/orders/{number} -> order page. Unknown user or order number -> None."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        owner = user(user_id)
        if owner is None:
            return None
        order_products = connection.execute(
            """SELECT full_products.*
            FROM orders
            JOIN order_products ON order_products.order_id = orders.id
            JOIN full_products ON full_products.id = order_products.product_id
            WHERE orders.user_id = %s AND orders.number = %s
            ORDER BY full_products.id""",
                (user_id,number,),
            ).fetchall()
        if order_products == []:
            return None
        total_price = 0
        for product in order_products:
            total_price += product["price"]
    return OrderDetail(number=number, total_price=total_price, items = order_products)


# Swipe


def rec_models() -> list[RecModel]:
    """/api/rec-models -> choose model, one of them is default."""
    result = []
    for model_id, model in MODELS.items():
            result.append(
                RecModel(
                    id=model_id,
                    name=model["name"],
                    description=model["description"],
                    is_default=(model_id == DEFAULT_MODEL),
                )
        )
    return result


def layout(user_id: int, model_id: str) -> Layout | None:
    """/api/users/{id}/recommendations?model= -> swipe: 21 categories, 10 cards each. Unknown user or model -> None."""
    if user(user_id) is None or model_id not in MODELS:
        return None

    all_categories = categories()
    category_rows = {}
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        for category in all_categories:
            category_rows[category.id] = connection.execute(
                "SELECT * FROM full_products WHERE category_id = %s ORDER BY id", (category.id,)
            ).fetchall()

    choose_cards = MODELS[model_id]["function"]
    chosen = choose_cards(user_id, category_rows)

    result = []
    for category in all_categories:
        result.append(LayoutCategory(category=category, products=chosen[category.id]))
    return Layout(categories=result)
