"""Server: takes requests from the app, asks db.py for data, sends JSON back.

One endpoint per request from schemas.py. No logic here, only:
  check params    wrong ones -> 422, FastAPI does it by annotations: product_id: int, limit: Limit
  None from data  unknown id -> 404
Try all requests in the browser: http://localhost:8080/docs
"""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

from app import db as data
from app.schemas import (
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

app = FastAPI(title="SWIPEFOOD")

# Params of long lists: ?offset=0&limit=20
Offset = Annotated[int, Query(ge=0)]  # ge: greater or equal
Limit = Annotated[int, Query(ge=1, le=100)]  # le: less or equal


def found(result):
    """Data as is, but None -> 404."""
    if result is None:
        raise HTTPException(status_code=404)
    return result


# Check that server works


@app.get("/api/hello")
def get_hello() -> dict[str, str]:
    return {"message": "Hello World"}


# Home tab


@app.get("/api/categories")
def get_categories() -> list[Category]:
    return data.categories()


@app.get("/api/categories/{category_id}")
def get_category(category_id: int) -> CategoryDetail:
    return found(data.category_detail(category_id))


@app.get("/api/aisles/{aisle_id}/products")
def get_aisle_products(aisle_id: int, offset: Offset = 0, limit: Limit = 20) -> Page[Product]:
    return found(data.aisle_products(aisle_id, offset, limit))


@app.get("/api/products/{product_id}")
def get_product(product_id: int) -> Product:
    return found(data.product(product_id))


@app.get("/api/search")
def get_search(
    q: Annotated[str | None, Query(min_length=2)] = None, offset: Offset = 0, limit: Limit = 20
) -> SearchResult:
    return data.search(q, offset, limit)


# Users and orders


@app.get("/api/users")
def get_users(
    query: Annotated[int | None, Query(ge=1)] = None, offset: Offset = 0, limit: Limit = 20
) -> Page[User]:
    return data.users(query, offset, limit)


@app.get("/api/users/{user_id}")
def get_user(user_id: int) -> User:
    return found(data.user(user_id))


@app.get("/api/users/{user_id}/orders")
def get_orders(user_id: int, offset: Offset = 0, limit: Limit = 20) -> Page[OrderSummary]:
    return found(data.orders(user_id, offset, limit))


@app.get("/api/users/{user_id}/orders/{number}")
def get_order(user_id: int, number: int) -> OrderDetail:
    return found(data.order(user_id, number))


# Swipe


@app.get("/api/rec-models")
def get_rec_models() -> list[RecModel]:
    return data.rec_models()


@app.get("/api/users/{user_id}/recommendations")
def get_recommendations(user_id: int, model: str) -> Layout:
    return found(data.layout(user_id, model))

# Website
app.frontend("/", directory="/site")