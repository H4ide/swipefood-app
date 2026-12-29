"""DB and backend tests. request -> main.py -> db.py -> postgres. The server itself is not started.

Needs the running database with all data.
The assumption is that the database is static; 
in a real database, the number of products, categories, subcategories, users, and orders may change. 
In our case, nothing changes. 
The only thing we could theoretically change is the number of users, 
because right now we're using only 10% based on another study.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)  # sends requests like a browser


def get_status(path):
    """Only the status: 200, 404..."""
    return client.get(path).status_code


def get_json(path):
    """Answer of a successful request."""
    response = client.get(path)
    assert response.status_code == 200, path
    return response.json()


def ids(items):
    """[{"id": 1, ...}, {"id": 2, ...}] -> [1, 2]"""
    return [item["id"] for item in items]


def test_hello():
    assert get_json("/api/hello") == {"message": "Hello World"}


# Categories


def test_categories():
    categories = get_json("/api/categories")
    assert len(categories) == 21
    assert categories[0] == {"id": 5, "name": "alcohol"}


# One category


def test_category_unknown():
    assert get_status("/api/categories/-10") == 404


def test_category_all_aisles_with_first_5_products():
    page = get_json("/api/categories/4")
    assert page["category"] == {"id": 4, "name": "produce"}

    aisles = {}
    for aisle in page["aisles"]:
        aisles[aisle["name"]] = ids(aisle["products"])
    assert aisles == {
        "fresh fruits": [143, 148, 260, 557, 1181],
        "fresh herbs": [157, 199, 1025, 1440, 1529],
        "fresh vegetables": [45, 99, 306, 312, 391],
        "packaged produce": [1672, 3265, 4724, 5068, 5985],
        "packaged vegetables fruits": [31, 43, 66, 89, 120],
    }
    assert len(page["aisles"]) == 5  # no repeats


# Products of one aisle: 382 in aisle 24


def test_aisle_products_unknown_aisle():
    assert get_status("/api/aisles/-10/products") == 404


def test_aisle_products_start():
    page = get_json("/api/aisles/24/products")  # offset=0 and limit=20 by default
    assert page["total"] == 382
    assert page["offset"] == 0
    assert page["limit"] == 20
    assert len(page["items"]) == 20
    assert page["items"][0]["name"] == "Organic Lemons"


def test_aisle_products_middle():
    page = get_json("/api/aisles/24/products?offset=20&limit=10")
    assert len(page["items"]) == 10
    assert page["items"][0]["name"] == "Whole Cantaloupe"


def test_aisle_products_end():
    page = get_json("/api/aisles/24/products?offset=380&limit=20")
    assert ids(page["items"]) == [49425, 49478]  # only 2 left


def test_aisle_products_after_the_end():
    page = get_json("/api/aisles/24/products?offset=400&limit=20")
    assert page["items"] == []
    assert page["total"] == 382


# One product


def test_product_unknown():
    assert get_status("/api/products/-10") == 404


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


# Search: 546 products with "ban"


def test_search_categories_and_products():
    result = get_json("/api/search?q=dairy")
    assert result["categories"] == [{"id": 16, "name": "dairy eggs"}]
    assert result["products"]["total"] == 319


def test_search_upper_and_lower_case():
    assert get_json("/api/search?q=BAN") == get_json("/api/search?q=ban")


def test_search_start():
    products = get_json("/api/search?q=ban&offset=0&limit=20")["products"]
    assert products["total"] == 546
    assert len(products["items"]) == 20
    for product in products["items"]:
        assert "ban" in product["name"].lower()


def test_search_middle():
    both = get_json("/api/search?q=ban&offset=0&limit=40")["products"]
    second = get_json("/api/search?q=ban&offset=20&limit=20")["products"]
    assert len(second["items"]) == 20
    assert second["items"] == both["items"][20:]


def test_search_end():
    products = get_json("/api/search?q=ban&offset=540&limit=20")["products"]
    assert len(products["items"]) == 6  # only 6 left


def test_search_after_the_end():
    products = get_json("/api/search?q=ban&offset=600&limit=20")["products"]
    assert products["items"] == []
    assert products["total"] == 546


def test_search_all():
    result = get_json("/api/search?offset=0&limit=3")
    assert len(result["categories"]) == 21
    assert result["products"]["total"] == 49688
    assert len(result["products"]["items"]) == 3


def test_search_nothing_found():
    result = get_json("/api/search?q=qqqqq")
    assert result["categories"] == []
    assert result["products"]["items"] == []
    assert result["products"]["total"] == 0


# Users: 1485 with 12 in the id


def test_users_start():
    page = get_json("/api/users?query=12&offset=0&limit=3")
    assert page["total"] == 1485
    assert ids(page["items"]) == [12, 112, 120]


def test_users_middle():
    page = get_json("/api/users?query=12&offset=1&limit=2")
    assert ids(page["items"]) == [112, 120]


def test_users_end():
    page = get_json("/api/users?query=12&offset=1480&limit=20")
    assert len(page["items"]) == 5  # only 5 left


def test_users_after_the_end():
    page = get_json("/api/users?query=12&offset=1500&limit=20")
    assert page["items"] == []
    assert page["total"] == 1485


def test_users_all():
    page = get_json("/api/users?offset=0&limit=3")
    assert page["total"] == 19435
    assert ids(page["items"]) == [1, 2, 3]


def test_users_nothing_found():
    page = get_json("/api/users?query=999999")
    assert page["items"] == []
    assert page["total"] == 0


# One user


def test_user_unknown():
    assert get_status("/api/users/-10") == 404


def test_user():
    assert get_json("/api/users/1") == {"id": 1, "total_orders": 11}


# Orders of one user: user 1 has 11, newest first


def test_orders_unknown_user():
    assert get_status("/api/users/-10/orders") == 404


def test_orders_start():
    page = get_json("/api/users/1/orders?offset=0&limit=3")
    assert page["total"] == 11
    assert [order["number"] for order in page["items"]] == [11, 10, 9]


def test_orders_middle():
    page = get_json("/api/users/1/orders?offset=5&limit=3")
    assert [order["number"] for order in page["items"]] == [6, 5, 4]


def test_orders_end():
    page = get_json("/api/users/1/orders?offset=9&limit=20")
    assert [order["number"] for order in page["items"]] == [2, 1]  # only 2 left


def test_orders_after_the_end():
    page = get_json("/api/users/1/orders?offset=20&limit=20")
    assert page["items"] == []
    assert page["total"] == 11


# One order


def test_order_unknown_user():
    assert get_status("/api/users/-10/orders/1") == 404


def test_order_unknown_number():
    assert get_status("/api/users/1/orders/12") == 404


def test_order_all_products():
    order = get_json("/api/users/1/orders/11")
    assert order["number"] == 11
    assert order["total_price"] == 11.0  # every price is 1.00
    assert len(set(ids(order["items"]))) == 11  # no repeats
    assert order["items"][0]["name"] == "Soda"


def test_order_same_as_in_the_list():
    for summary in get_json("/api/users/1/orders")["items"]:
        order = get_json(f"/api/users/1/orders/{summary['number']}")
        assert len(order["items"]) == summary["item_count"]
        assert order["total_price"] == summary["total_price"]
        assert order["items"][:2] == summary["preview"]


# Swipe


def test_rec_models():
    models = get_json("/api/rec-models")
    assert ids(models) == ["first", "random"]
    assert [model["is_default"] for model in models] == [True, False]


def test_layout_unknown_user_or_model():
    assert get_status("/api/users/-10/recommendations?model=first") == 404
    assert get_status("/api/users/1/recommendations?model=unknown") == 404


def test_layout_21_categories_10_cards():
    for model in ["first", "random"]:
        layout = get_json(f"/api/users/1/recommendations?model={model}")
        assert len(layout["categories"]) == 21
        for block in layout["categories"]:
            assert len(set(ids(block["products"]))) == 10  # no repeats
            for product in block["products"]:
                assert product["category_id"] == block["category"]["id"]


def test_layout_first_same_for_all_users():
    user_1 = get_json("/api/users/1/recommendations?model=first")
    user_2 = get_json("/api/users/2/recommendations?model=first")
    assert user_1 == user_2


def test_layout_random_own_for_each_user():
    user_1 = get_json("/api/users/1/recommendations?model=random")
    user_1_again = get_json("/api/users/1/recommendations?model=random")
    user_2 = get_json("/api/users/2/recommendations?model=random")
    assert user_1 == user_1_again
    assert user_1 != user_2


# Wrong params


def test_422_wrong_params():
    paths = [
        "/api/categories/abc",
        "/api/aisles/1/products?limit=abc",
        "/api/aisles/1/products?limit=0",
        "/api/aisles/1/products?limit=101",
        "/api/aisles/1/products?offset=-1",
        "/api/products/abc",
        "/api/search?q=b",
        "/api/users?query=",
        "/api/users?query=abc",
        "/api/users?query=0",
        "/api/users/1/recommendations",
    ]
    for path in paths:
        assert get_status(path) == 422, path
