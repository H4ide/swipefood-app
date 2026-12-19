-- We select users and orders like Li et al. (2023), "A Next Basket Recommendation Reality Check":
-- https://github.com/liming-7/A-Next-Basket-Recommendation-Reality-Check/blob/main/preprocess/Instacart.py
--
-- Their steps:
-- 1. Remove orders without products (all orders with eval_set = 'test')
-- 2. Keep the first 10% of users (user_id <= 20620)
-- 3. Keep users with 3 to 50 orders
-- 4. Split orders of each user: the last order is for predictions, the others are for training/history
-- 5. Remove rare products (ordered less than 17 times, last orders are not counted)
-- 6. Remove users who have no last order or less than 2 orders before it after step 5
--    (not in their script, we found it from their published data)
--
-- We repeat the same steps. But, For these selected users (19,435), our database will display their complete orders, including rare products. 
-- This does not affect training, predictions, or model evaluation. 
-- It is done solely so that we can easily see in the app what users are ordering, taking all products into account.    

CREATE TEMP TABLE all_orders(
    order_id integer PRIMARY KEY,
    user_id integer NOT NULL,
    eval_set text,
    order_number integer NOT NULL,
    order_dow integer,
    order_hour_of_day integer,
    days_since_prior_order real
);
COPY all_orders FROM '/data/orders.csv' (FORMAT csv, HEADER);

CREATE TEMP TABLE all_order_products(
    order_id integer NOT NULL,
    product_id integer NOT NULL,
    add_to_cart_order integer,
    reordered integer NOT NULL
);
COPY all_order_products FROM '/data/order_products__prior.csv' (FORMAT csv, HEADER);
COPY all_order_products FROM '/data/order_products__train.csv' (FORMAT csv, HEADER);

-- 1.
DELETE FROM all_orders
WHERE eval_set = 'test';
-- 2-3.
CREATE TEMP TABLE some_users AS
SELECT user_id, count(*) AS total_orders
FROM all_orders
WHERE user_id <= (SELECT count(DISTINCT user_id) * 0.1 FROM all_orders)
GROUP BY user_id
HAVING count(*) BETWEEN 3 AND 50;
-- 4.
CREATE TEMP TABLE user_orders AS
SELECT all_orders.order_id, some_users.user_id, some_users.total_orders, all_orders.order_number
FROM some_users
JOIN all_orders ON all_orders.user_id = some_users.user_id;
-- 5.
CREATE TEMP TABLE common_products AS
SELECT all_order_products.product_id
FROM all_order_products
JOIN user_orders ON user_orders.order_id = all_order_products.order_id
WHERE user_orders.order_number < user_orders.total_orders
GROUP BY all_order_products.product_id
HAVING count(*) >= 17;

UPDATE products
SET models_see_it = true
WHERE id IN (SELECT product_id FROM common_products);

-- 6.
CREATE TEMP TABLE non_empty_orders AS
SELECT DISTINCT user_orders.user_id, user_orders.order_number, user_orders.total_orders
FROM user_orders
JOIN all_order_products ON all_order_products.order_id = user_orders.order_id
JOIN common_products ON common_products.product_id = all_order_products.product_id;

INSERT INTO users (id, total_orders)
SELECT user_id, total_orders
FROM non_empty_orders
GROUP BY user_id, total_orders
HAVING max(order_number) = total_orders AND count(*) >= 3;

-- Fill orders and their products, rare products too
INSERT INTO orders (id, user_id, number)
SELECT user_orders.order_id, user_orders.user_id, user_orders.order_number
FROM user_orders
JOIN users ON users.id = user_orders.user_id;

INSERT INTO order_products (order_id, product_id)
SELECT all_order_products.order_id, all_order_products.product_id
FROM all_order_products
JOIN orders ON orders.id = all_order_products.order_id;
