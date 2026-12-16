"""Tests of fake.py. Run: docker compose --progress quiet run --rm --build test"""

from app import fake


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
