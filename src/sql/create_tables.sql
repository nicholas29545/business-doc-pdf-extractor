CREATE TABLE IF NOT EXISTS metadata (
    id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    file_type TEXT,
    subdirectory TEXT,
    extension TEXT,
    full_path TEXT NOT NULL,
    created_at DATETIME
);

CREATE TABLE IF NOT EXISTS inventory_monthly_category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    report_date DATETIME,
    category TEXT,
    category_id INTEGER,
    product TEXT,
    units_sold INTEGER,
    stock INTEGER,
    price REAL
);

CREATE TABLE IF NOT EXISTS inventory_monthly (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    report_date DATETIME,
    category TEXT,
    product TEXT,
    units_sold INTEGER,
    stock INTEGER,
    price REAL
);

CREATE TABLE IF NOT EXISTS invoice_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id INTEGER NOT NULL,
    customer_id TEXT NOT NULL,
    order_date DATETIME,
    name TEXT,
    address TEXT,
    city TEXT,
    postcode TEXT,
    country TEXT,
    phone TEXT,
    fax TEXT
);

CREATE TABLE IF NOT EXISTS invoice_order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id INTEGER NOT NULL,
    order_item_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    order_date DATETIME,
    order_product_id INTEGER,
    product_name TEXT,
    quantity INTEGER,
    unit_price REAL
);

CREATE TABLE IF NOT EXISTS purchase_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id INTEGER NOT NULL,
    order_date DATETIME,
    customer_name TEXT
);

CREATE TABLE IF NOT EXISTS purchase_order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id INTEGER NOT NULL,
    order_item_id TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    product_name TEXT,
    quantity INTEGER,
    unit_price REAL
);

CREATE TABLE IF NOT EXISTS shipping_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id TEXT NOT NULL,
    ship_name TEXT,
    ship_address TEXT,
    ship_city TEXT,
    ship_region TEXT,
    ship_postcode TEXT,
    ship_country TEXT,
    customer_id TEXT NOT NULL,
    customer_name TEXT,
    employee_name TEXT,
    shipper_id INTEGER,
    shipper_name TEXT,
    order_date DATETIME,
    shipped_date DATETIME,
    total_price REAL
);

CREATE TABLE IF NOT EXISTS shipping_order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id TEXT NOT NULL,
    order_id TEXT NOT NULL,
    order_item_id TEXT NOT NULL,
    product TEXT,
    quantity INTEGER,
    unit_price REAL,
    total REAL
);