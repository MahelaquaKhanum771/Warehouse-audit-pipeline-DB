-- 1. PRODUCTS TABLE & MASTER CATALOG
CREATE TABLE products (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL CHECK (unit_cost > 0),
    selling_price DECIMAL(10,2) NOT NULL CHECK (selling_price > unit_cost),
    min_stock DECIMAL(10,2) NOT NULL,
    max_stock DECIMAL(10,2) NOT NULL
);

-- Insert 25 Master Products (PROD-1 to PROD-25)
INSERT INTO products (product_id, product_name, category, unit_cost, selling_price, min_stock, max_stock) VALUES
('PROD-1', 'Wooden Toothpick Box (500 pcs)', 'Home Essentials', 30.00, 79.00, 20, 500),
('PROD-2', 'Cotton Double Bed Sheet Set', 'Home & Kitchen', 450.00, 899.00, 10, 200),
('PROD-3', 'Stainless Steel Water Bottle (1L)', 'Home & Kitchen', 180.00, 349.00, 15, 300),
('PROD-4', 'Wireless Ergonomic Mouse', 'Electronics', 350.00, 699.00, 10, 150),
('PROD-5', 'Mechanical Gaming Keyboard', 'Electronics', 1200.00, 2499.00, 5, 80),
('PROD-6', 'Bluetooth Noise Canceling Earbuds', 'Electronics', 800.00, 1599.00, 10, 100),
('PROD-7', 'Smart Fitness Watch', 'Electronics', 1500.00, 2999.00, 5, 60),
('PROD-8', 'Men''s Slim Fit Denim Jeans', 'Apparel', 550.00, 1199.00, 15, 250),
('PROD-9', 'Women''s Oversized Cotton T-Shirt', 'Apparel', 220.00, 499.00, 20, 400),
('PROD-10', 'Running Sports Shoes', 'Apparel', 750.00, 1699.00, 10, 120),
('PROD-11', 'Organic Green Tea (100 Bags)', 'Grocery', 120.00, 249.00, 25, 500),
('PROD-12', 'Dark Roast Coffee Beans (500g)', 'Grocery', 280.00, 549.00, 20, 300),
('PROD-13', 'Aloe Vera Moisturizing Lotion', 'Beauty', 90.00, 199.00, 30, 450),
('PROD-14', 'Vitamin C Face Serum (30ml)', 'Beauty', 210.00, 449.00, 15, 250),
('PROD-15', 'Yoga Mat non-slip (6mm)', 'Sports', 310.00, 699.00, 10, 150),
('PROD-16', 'Adjustable Resistance Bands Set', 'Sports', 150.00, 349.00, 20, 300),
('PROD-17', 'Ceramic Coffee Mug (Set of 2)', 'Home Essentials', 140.00, 299.00, 15, 200),
('PROD-18', 'Bamboo Chopping Board', 'Home & Kitchen', 160.00, 349.00, 15, 250),
('PROD-19', 'USB-C Fast Charging Cable (2m)', 'Electronics', 120.00, 299.00, 20, 400),
('PROD-20', 'Airtight Glass Storage Jar Set (3 pcs)', 'Home & Kitchen', 280.00, 599.00, 12, 200),
('PROD-21', 'Laptop Cooling Pad with Dual Fan', 'Electronics', 450.00, 899.00, 8, 120),
('PROD-22', 'Microfiber Cleaning Cloth Pack (6 pcs)', 'Home Essentials', 90.00, 199.00, 25, 500),
('PROD-23', 'LED Desk Study Lamp (Rechargeable)', 'Electronics', 320.00, 649.00, 10, 150),
('PROD-24', 'Non-Stick Frying Pan (24cm)', 'Home & Kitchen', 420.00, 849.00, 10, 180),
('PROD-25', 'Heavy-Duty Extension Power Strip (4 Socket)', 'Home Essentials', 250.00, 499.00, 15, 300);

-- 2. INVENTORY LOGS TABLE
CREATE TABLE inventory_logs (
    log_id VARCHAR(100) PRIMARY KEY,
    product_id VARCHAR(20) REFERENCES products(product_id),
    stock_quantity_raw INT NOT NULL,
    stock_quantity_clean INT,
    transaction_type VARCHAR(30) NOT NULL,
    warehouse_location VARCHAR(50) NOT NULL,
    data_status VARCHAR(30) CHECK (data_status IN ('Clean', 'Corrected_by_AI', 'Flagged_Anomaly')),
    verification_status VARCHAR(30) CHECK (verification_status IN ('Verified', 'Need_Verification', 'Pending_Warehouse_Audit')),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_date DATE NOT NULL,
    month_name VARCHAR(20) NOT NULL
);

-- 3. SALES ORDERS TABLE
CREATE TABLE sales_orders (
    order_id VARCHAR(30) PRIMARY KEY,
    product_id VARCHAR(20) REFERENCES products(product_id),
    order_date TIMESTAMP NOT NULL,
    order_quantity INT NOT NULL CHECK (order_quantity > 0),
    unit_price DECIMAL(10,2) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    customer_location VARCHAR(50) NOT NULL,
    delivery_status VARCHAR(30) NOT NULL,
    month_name VARCHAR(20) GENERATED ALWAYS AS (TRIM(TO_CHAR(order_date, 'Month YYYY'))) STORED
);

-- 4. AI AUDIT LOGS TABLE
CREATE TABLE ai_audit_logs (
    audit_id BIGSERIAL PRIMARY KEY,
    log_id VARCHAR(100) REFERENCES inventory_logs(log_id),
    error_type VARCHAR(100) NOT NULL,
    column_flagged VARCHAR(50) NOT NULL,
    original_value VARCHAR(100) NOT NULL,
    corrected_value VARCHAR(100) NOT NULL,
    verification_status VARCHAR(100) NOT NULL,
    reason_and_reference TEXT NOT NULL,
    agent_id VARCHAR(30) NOT NULL,
    created_date DATE NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. CUSTOMERS LOGS TABLE
CREATE TABLE customers_logs (
    customer_id BIGSERIAL PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    customer_location VARCHAR(100) NOT NULL,
    created_date DATE NOT NULL,
    month_name TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
