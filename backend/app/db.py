import psycopg
from psycopg.rows import dict_row

from app.schemas import Category

DATABASE = "host=postgres dbname=swipefood user=swipefood password=swipefood"


def categories() -> list[Category]:
    """/api/categories -> home: all 21 categories."""
    with psycopg.connect(DATABASE, row_factory=dict_row) as connection:
        rows = connection.execute("SELECT id, name FROM categories ORDER BY name").fetchall()

    result = []
    for row in rows:
        result.append(Category(id=row["id"], name=row["name"]))
    return result