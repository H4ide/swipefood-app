"""Tests of main.py: real requests, but without a running server."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)  # sends requests like a browser

USER_1_ORDERS = 4 + 1 % 97  # formula from fake.user(): 4 + user_id % 97


def get_json(path):
    """Answer of a successful request."""
    response = client.get(path)
    assert response.status_code == 200, path
    return response.json()


# Right answers


def test_hello():
    assert get_json("/api/hello") == {"message": "Hello World"}


def test_categories():
    categories = get_json("/api/categories")
    assert len(categories) == 21
    assert categories[0] == {"id": 5, "name": "alcohol"}

"""
def test_category():
    page = get_json("/api/categories/4")
    assert page["category"]["name"] == "produce"
    assert len(page["aisles"]) == 5


def test_aisle_products():
    page = get_json("/api/aisles/24/products?offset=20&limit=10")
    assert page["total"] == 382
    assert page["offset"] == 20
    assert page["limit"] == 10
    assert len(page["items"]) == 10


def test_offset_and_limit_by_default():
    page = get_json("/api/aisles/24/products")
    assert page["offset"] == 0
    assert page["limit"] == 20


def test_product():
    assert get_json("/api/products/1") == {
        "id": 1,
        "name": "Chocolate Sandwich Cookies",
        "category_id": 19,
        "category_name": "snacks",
        "aisle_id": 61,
        "aisle_name": "cookies cakes",
        "price": 1.0,
    }


def test_search():
    result = get_json("/api/search?q=dairy")
    assert result["categories"][0]["name"] == "dairy eggs"
    assert result["products"]["total"] == 319


def test_users():
    page = get_json("/api/users?query=12&limit=2")
    assert page["total"] == 1 + 10 + 100 + 1000 + 10000  # 12, 12x, 12xx, 12xxx, 12xxxx
    assert page["items"][0]["id"] == 12


def test_user():
    assert get_json("/api/users/1") == {"id": 1, "order_count": USER_1_ORDERS}


def test_orders():
    page = get_json("/api/users/1/orders")
    assert page["total"] == USER_1_ORDERS
    assert page["items"][0]["number"] == USER_1_ORDERS  # newest first


def test_order():
    order = get_json(f"/api/users/1/orders/{USER_1_ORDERS}")
    assert order["number"] == USER_1_ORDERS
    assert order["total_price"] == len(order["items"])  # every price is 1.00


def test_rec_models():
    models = get_json("/api/rec-models")
    assert [model["id"] for model in models] == ["first", "random"]


def test_recommendations():
    layout = get_json("/api/users/1/recommendations?model=random")
    assert len(layout["categories"]) == 21


# Errors


def test_404_unknown_id():
    paths = [
        "/api/categories/999",
        "/api/aisles/999/products",
        "/api/products/0",
        "/api/users/0",
        "/api/users/0/orders",
        "/api/users/1/orders/10100",
        "/api/users/0/recommendations?model=first",
        "/api/users/1/recommendations?model=unknown",
    ]
    for path in paths:
        assert client.get(path).status_code == 404, path


def test_422_bad_params():
    paths = [
        "/api/products/abc",
        "/api/aisles/1/products?limit=abc",
        "/api/aisles/1/products?offset=-1",
        "/api/search",
        "/api/search?q=b",
        "/api/users",
        "/api/users?query=",
        "/api/users?query=abc",
        "/api/users?query=0",
        "/api/users/1/recommendations",
    ]
    for path in paths:
        assert client.get(path).status_code == 422, path
"""