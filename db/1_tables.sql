-- initialization for every table we need for out data from Instacart 
CREATE TABLE categories(
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE aisles(
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE products(
    id         integer PRIMARY KEY,
    name text NOT NULL,
    aisle_id integer NOT NULL REFERENCES aisles (id),
    category_id integer NOT NULL REFERENCES categories (id),
    models_see_it boolean NOT NULL DEFAULT false
);
 
CREATE INDEX products_by_aisle ON products (aisle_id, id);
CREATE INDEX products_by_category ON products (category_id, id);

CREATE TABLE users(
    id         integer PRIMARY KEY,
    total_orders integer NOT NULL
);

CREATE TABLE orders(
    id      integer PRIMARY KEY, -- order_id
    user_id integer NOT NULL REFERENCES users (id),
    number  integer NOT NULL,
    UNIQUE (user_id, number)
);

CREATE TABLE order_products(
    order_id integer NOT NULL REFERENCES orders (id),
    product_id integer NOT NULL REFERENCES products (id),
    PRIMARY KEY (order_id, product_id)
);

-- we reuse this view multiple times in bd.py, so we don't repeat the code
CREATE VIEW full_products AS
    SELECT products.id, products.name,
        products.category_id AS category_id, categories.name AS category_name,
        products.aisle_id AS aisle_id, aisles.name AS aisle_name, 1.0 AS price
    FROM products
    JOIN categories ON categories.id = products.category_id
    JOIN aisles ON aisles.id = products.aisle_id;