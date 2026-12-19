"""Fake models for swipe: return a set of cards for a user, split by categories.

One model is default: the app takes it automatically at first start and after changing user.
"""

import random

CARDS_PER_CATEGORY = 10  # swipe cards in one category


def first_model(user_id: int, category_rows: dict) -> dict:
    """Model "first": first 10 products of each category, same for all users.

    category id -> chosen rows of full_products: {1: [10 rows], 2: [10 rows], ...}
    """
    chosen = {}
    for category_id, rows in category_rows.items():
        chosen[category_id] = rows[:CARDS_PER_CATEGORY]
    return chosen


def random_model(user_id: int, category_rows: dict) -> dict:
    """Model "random": 10 random products of each category, own for each user.

    category id -> chosen rows of full_products: {1: [10 rows], 2: [10 rows], ...}
    """
    rng = random.Random(user_id)  # same user -> always same cards
    chosen = {}
    for category_id, rows in category_rows.items():
        chosen[category_id] = rng.sample(rows, CARDS_PER_CATEGORY)
    return chosen


MODELS = {
    "first": {
        "name": "First",
        "description": "Fake: first products of each category, same for all users",
        "function": first_model,
    },
    "random": {
        "name": "Random",
        "description": "Fake: random products of each category, own for each user",
        "function": random_model,
    },
}
DEFAULT_MODEL = "first"  # key from MODELS; taken automatically after changing user
