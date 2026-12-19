"""API responses. Each endpoint returns one of these classes.

All requests are GET, prefix /api (everything else is the app itself).
Example: http://<server-ip>:8080/api/users/1/recommendations?model=first

Where in the app                        Request                              Answer

Home tab
  Home                                  /categories                          list[Category]
  Home > category                       /categories/{id}                     CategoryDetail
  Home > category > aisle > show all    /aisles/{id}/products?offset&limit   Page[Product]
  Home > category > aisle > product     /products/{id}                       Product
  Home > search                         /search?q&offset&limit               SearchResult
  Home > search > product               /products/{id}                       Product
  Home > category > swipe this category /users/{id}/recommendations?model=   Layout (opens at this category)

Swipe tab
  Swipe                                 /users/{id}/recommendations?model=   Layout
  Swipe > choose model                  /rec-models                          list[RecModel]

Cart tab
  Cart                                  - (cart is stored on the phone)      -
  Cart > orders                         /users/{id}/orders?offset&limit      Page[OrderSummary]
  Cart > orders > order                 /users/{id}/orders/{number}          OrderDetail
  Cart > orders > order > reorder       - (puts items into the cart)         -

Account tab
  Account                               /users/{id}                          User
  Account > choose user                 /users?query&offset&limit            Page[User]
  Account (shows current model name)    /rec-models                          list[RecModel]
  Account > order history               /users/{id}/orders?offset&limit      Page[OrderSummary]

No screen
  docker check                          /health                              Health

Params:
  {id}, {number}   number in the path, e.g. /products/24852
  offset, limit    long lists by parts: skip `offset`, take `limit` (default 0 and 20, limit <= 100)
  q                search text, at least 2 letters; found anywhere in the name,
                   upper/lower case does not matter: "ban" -> "Banana", "Organic Bananas"...
  query            part of a user id, e.g. 12 -> 12, 112, 120...
                   with an empty field the app does not send request and shows nothing
  model            RecModel.id, e.g. first

Order of lists:
  categories, aisles, search            by name
  products of one aisle                 by id
  users                                 by id
  orders                                newest first
  swipe                                 chosen by the model

Errors (told apart by HTTP status only):
  404  unknown id: category, aisle, product, user, order, model
  422  bad params, e.g. limit=abc or q shorter than 2 letters
  500  server error
"""

# Pydantic: data library of FastAPI.
# BaseModel: type checks, JSON, /docs, frontend types.
from pydantic import BaseModel


# Catalog


class Category(BaseModel):
    """Category, 21 total. Home tiles."""

    id: int
    name: str


class Product(BaseModel):
    """Product, ~50k total. Used in most responses."""

    id: int
    name: str
    category_id: int
    category_name: str
    aisle_id: int
    aisle_name: str
    price: float  # no prices in Instacart, always 1.00


class Aisle(BaseModel):
    """Subcategory, 134 total. Category page."""

    id: int
    name: str
    products: list[Product]  # first 5 in database order, the rest via "show all"


class CategoryDetail(BaseModel):
    """Category page."""

    category: Category
    aisles: list[Aisle]


class Page[T](BaseModel):
    """Part of a long list, the app loads the next part while scrolling. T = item type.

    Used only for long lists:
      Page[Product]       show all, search results
      Page[User]          choose user
      Page[OrderSummary]  orders
      
    Short lists (categories, aisles of one category, models) are sent whole as list[...].
    In a real-world application, the number of categories, aisles, 
    and models would always be roughly fixed, 
    unlike the number of purchases made by a user, 
    the number of user lists, or the number of orders placed by each user.
    """

    items: list[T]
    total: int  # size of the whole list
    offset: int  # items skipped
    limit: int  # page size


class SearchResult(BaseModel):
    """Search by name."""

    categories: list[Category]
    products: Page[Product]


# Users and orders


class User(BaseModel):
    """Instacart user, 19 435 total. No names, only id."""

    id: int
    total_orders: int


class OrderSummary(BaseModel):
    """Order in the orders list."""

    number: int  # 1 = first order of the user
    item_count: int
    total_price: float
    preview: list[Product]  # first two products


class OrderDetail(BaseModel):
    """Order page. Reorder puts items into the cart."""

    number: int
    total_price: float
    items: list[Product]  # quantity is always 1


# Recommendations


class RecModel(BaseModel):
    """Recommendation model to choose for swipe."""

    id: str  # used in ?model=
    name: str
    description: str
    is_default: bool  # exactly one; set at first start and after changing user


class LayoutCategory(BaseModel):
    """Swipe category with its cards."""

    category: Category
    products: list[Product]  # in model order


class Layout(BaseModel):
    """Swipe for one user and one model (both are in the request)."""

    categories: list[LayoutCategory]  # in display order


# Service


class Health(BaseModel):
    """Server check, used by docker."""

    version: str
    db: bool  # can the server reach the database
