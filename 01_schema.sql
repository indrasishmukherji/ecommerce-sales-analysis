-- 01_schema.sql  |  NovaMart e-commerce database (SQLite / easily portable to PostgreSQL & MySQL)
-- The Python cleaning script loads data into novamart.db; this DDL documents the intended model
-- and lets you rebuild the DB in any engine (then import the CSVs from data/clean/).

CREATE TABLE customers (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    gender        TEXT,
    age           INTEGER,
    age_group     TEXT,
    city          TEXT,
    state         TEXT,
    region        TEXT,
    segment       TEXT,
    email         TEXT,
    signup_date   DATE
);

CREATE TABLE products (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    sub_category TEXT NOT NULL,
    cost_price   REAL NOT NULL,
    unit_price   REAL NOT NULL,
    unit_margin  REAL,
    margin_pct   REAL
);

CREATE TABLE orders (
    order_id       TEXT PRIMARY KEY,
    customer_id    TEXT NOT NULL REFERENCES customers(customer_id),
    order_date     DATE NOT NULL,
    ship_date      DATE,
    ship_mode      TEXT,
    payment_method TEXT,
    order_status   TEXT CHECK (order_status IN ('Delivered','Cancelled','Returned')),
    delivery_days  INTEGER,
    order_year     INTEGER,
    order_month    INTEGER,
    year_month     TEXT,
    quarter        TEXT,
    day_of_week    TEXT
);

CREATE TABLE order_items (
    order_item_id   TEXT PRIMARY KEY,
    order_id        TEXT NOT NULL REFERENCES orders(order_id),
    product_id      TEXT NOT NULL REFERENCES products(product_id),
    quantity        INTEGER CHECK (quantity > 0),
    discount        REAL,
    gross_sales     REAL,
    discount_amount REAL,
    net_sales       REAL,
    cogs            REAL,
    profit          REAL
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date     ON orders(order_date);
CREATE INDEX idx_items_order     ON order_items(order_id);
CREATE INDEX idx_items_product   ON order_items(product_id);
