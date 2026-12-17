"""Tests of fake.py. Run: docker compose --progress quiet run --rm --build backend-test"""

from app import fake, fake_models


# Catalog


def test_products_file():
    assert len(fake.read_csv(fake.PRODUCTS_FILE)) == 49688


def test_categories():
    categories = fake.categories()
    assert len(categories) == 21
    assert categories[0].name == "frozen"


def test_product():
    cookies = fake.product(1)
    assert cookies.name == "Chocolate Sandwich Cookies"
    assert cookies.category_name == "snacks"
    assert cookies.aisle_name == "cookies cakes"


def test_unknown_product():
    assert fake.product(0) is None


def test_category_detail():
    page = fake.category_detail(4)
    assert page.category.name == "produce"
    assert [aisle.id for aisle in page.aisles] == [16, 24, 32, 83, 123]
    fresh_herbs = page.aisles[0]
    assert fresh_herbs.name == "fresh herbs"
    assert fresh_herbs.products[0].name == "Living Organic Cilantro"


def test_category_detail_5_products_of_this_category():
    for aisle in fake.category_detail(4).aisles:
        assert len(aisle.products) == 5
        for item in aisle.products:
            assert item.category_id == 4
            assert item.aisle_id == aisle.id


def test_unknown_category():
    assert fake.category_detail(999) is None


def test_aisle_products_first_part():
    page = fake.aisle_products(24, offset=0, limit=20)
    assert page.total == 382
    assert len(page.items) == 20
    assert page.items[0].name == "Organic Lemons"
    for item in page.items:
        assert item.aisle_id == 24


def test_aisle_products_next_part():
    page = fake.aisle_products(24, offset=20, limit=20)
    assert len(page.items) == 20
    assert page.items[0].name == "Whole Cantaloupe"


def test_aisle_products_last_part():
    page = fake.aisle_products(24, offset=380, limit=20)
    assert len(page.items) == 2  # 382 total
    assert page.items[1].name == "Frozen Organic Strawberries"


def test_aisle_products_after_the_end():
    page = fake.aisle_products(24, offset=400, limit=20)
    assert page.items == []
    assert page.total == 382


def test_unknown_aisle():
    assert fake.aisle_products(999, offset=0, limit=20) is None


# Search


def test_search_products():
    result = fake.search("ban", offset=0, limit=20)
    assert result.products.total == 546
    assert len(result.products.items) == 20
    for item in result.products.items:
        assert "ban" in item.name.lower()


def test_search_case_does_not_matter():
    assert fake.search("BAN", offset=0, limit=20) == fake.search("ban", offset=0, limit=20)


def test_search_categories():
    result = fake.search("dairy", offset=0, limit=20)
    assert len(result.categories) == 1
    assert result.categories[0].name == "dairy eggs"


def test_search_nothing_found():
    result = fake.search("qqqqq123123123", offset=0, limit=20)
    assert result.categories == []
    assert result.products.items == []
    assert result.products.total == 0


# Users

USER_1_ORDERS = 4 + 1 % 97  # formula from fake.user(): 4 + user_id % 97


def test_user():
    assert fake.user(1).order_count == USER_1_ORDERS
    assert fake.user(206209).id == 206209  # last user


def test_unknown_user():
    assert fake.user(0) is None


def test_users_start_with_query():
    page = fake.users(12, offset=0, limit=3)
    assert page.total == 1 + 10 + 100 + 1000 + 10000  # 12, 12x, 12xx, 12xxx, 12xxxx
    assert [user.id for user in page.items] == [12, 120, 121]


def test_users_nothing_found():
    assert fake.users(999999, offset=0, limit=20).total == 0


# Orders


def test_orders_newest_first():
    page = fake.orders(1, offset=0, limit=20)
    assert page.total == USER_1_ORDERS
    newest_first = list(range(USER_1_ORDERS, 0, -1))  # 5, 4, 3, 2, 1
    assert [order.number for order in page.items] == newest_first


def test_orders_next_part():
    page = fake.orders(1, offset=USER_1_ORDERS - 2, limit=20)  # skip all but the last two
    assert page.total == USER_1_ORDERS
    assert [order.number for order in page.items] == [2, 1]


def test_order_same_as_in_list():
    for summary in fake.orders(1, offset=0, limit=20).items:
        detail = fake.order(1, summary.number)
        assert len(detail.items) == summary.item_count
        assert detail.total_price == summary.total_price
        assert [item.name for item in detail.items[:2]] == summary.preview


def test_unknown_order():
    assert fake.orders(0, offset=0, limit=20) is None
    assert fake.order(0, 1) is None
    assert fake.order(1, 0) is None
    assert fake.order(1, USER_1_ORDERS + 1) is None


# Swipe


def test_one_default_model():
    defaults = [model.id for model in fake.rec_models() if model.is_default]
    assert defaults == [fake_models.DEFAULT_MODEL]


def test_layout_21_categories_10_cards():
    for model in fake.rec_models():
        layout = fake.layout(1, model.id)
        assert len(layout.categories) == 21
        for block in layout.categories:
            product_ids = set()
            for item in block.products:
                assert item.category_id == block.category.id
                product_ids.add(item.id)
            assert len(product_ids) == 10  # no repeats


def test_layout_first_same_for_all_users():
    assert fake.layout(1, "first") == fake.layout(2, "first")


def test_layout_random_own_for_each_user():
    assert fake.layout(1, "random") == fake.layout(1, "random")
    assert fake.layout(1, "random") != fake.layout(2, "random")


def test_unknown_layout():
    assert fake.layout(0, "first") is None
    assert fake.layout(1, "unknown") is None
