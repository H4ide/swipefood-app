COPY categories (id, name) FROM '/data/departments.csv' (FORMAT csv, HEADER);
COPY aisles (id, name) FROM '/data/aisles.csv' (FORMAT csv, HEADER);
COPY products (id, name, aisle_id, category_id) FROM '/data/products.csv' (FORMAT csv, HEADER);
