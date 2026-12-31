import random
import time
from datetime import date, datetime, timedelta, timezone
from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY, WAREHOUSES, TX_TYPES, BATCH_SIZE

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

MASTER_PRODUCTS = [
    ("PROD-1", 79.00),
    ("PROD-2", 899.00),
    ("PROD-3", 349.00),
    ("PROD-4", 699.00),
    ("PROD-5", 2499.00),
    ("PROD-6", 1599.00),
    ("PROD-7", 2999.00),
    ("PROD-8", 1199.00),
    ("PROD-9", 499.00),
    ("PROD-10", 1699.00),
    ("PROD-11", 249.00),
    ("PROD-12", 549.00),
    ("PROD-13", 199.00),
    ("PROD-14", 449.00),
    ("PROD-15", 699.00),
    ("PROD-16", 349.00),
    ("PROD-17", 299.00),
    ("PROD-18", 349.00),
    ("PROD-19", 299.00),
    ("PROD-20", 599.00),
    ("PROD-21", 899.00),
    ("PROD-22", 199.00),
    ("PROD-23", 649.00),
    ("PROD-24", 849.00),
    ("PROD-25", 499.00),
]

LOCATIONS = [
    "Kolkata Salt Lake",
    "Kolkata Park Street",
    "Kolkata Jadavpur",
    "Mumbai Andheri",
    "Mumbai Bandra",
    "Mumbai Colaba",
    "Bangalore Indiranagar",
    "Bangalore Koramangala",
    "Bangalore Whitefield",
    "Delhi Connaught Place",
    "Delhi Dwarka",
    "Delhi Lajpat Nagar",
]

CITIES = ["Mumbai", "Delhi", "Bangalore", "Kolkata"]
STATUSES = ["Delivered", "Shipped", "Processing", "Cancelled"]


def _push_batches(table_name: str, rows: list[dict], conflict_col: str):
    for i in range(0, len(rows), BATCH_SIZE):
        supabase.table(table_name).upsert(
            rows[i : i + BATCH_SIZE], on_conflict=conflict_col
        ).execute()
        time.sleep(0.1)


def generate_inventory_logs(total_rows: int = 700, seed: int = 42):
    rng = random.Random(seed)
    anomaly_indices = set(rng.sample(range(1, total_rows + 1), min(75, total_rows)))
    rows = []

    for i in range(1, total_rows + 1):
        product_id, _ = rng.choice(MASTER_PRODUCTS)
        tx_type = rng.choice(TX_TYPES)
        location = rng.choice(WAREHOUSES)
        dt = datetime.now(timezone.utc) - timedelta(days=rng.randint(0, 30))
        raw_qty = rng.randint(50, 400)

        if i in anomaly_indices:
            kind = i % 6
            if kind == 0:
                raw_qty, tx_type = -15, "ADJUSTMENT"
            elif kind == 1:
                raw_qty, tx_type = 0, "OUTBOUND"
            elif kind == 2:
                raw_qty, tx_type = 720, "INBOUND"
            elif kind == 3:
                raw_qty, tx_type = 5, "OUTBOUND"
            elif kind == 4:
                location = "WH-INVALID-99"
            else:
                dt = datetime(2024, 1, 10, 10, 0, 0, tzinfo=timezone.utc)

        rows.append({
            "log_id": f"LOG-{i:03d}",
            "product_id": product_id,
            "stock_quantity_raw": raw_qty,
            "stock_quantity_clean": None,
            "transaction_type": tx_type,
            "warehouse_location": location,
            "data_status": None,
            "verification_status": None,
            "last_updated": dt.isoformat(),
            "created_date": dt.date().isoformat(),
            "month_name": dt.strftime("%B %Y"),
        })

    _push_batches("inventory_logs", rows, "log_id")
    print(f"Inventory pushed: {len(rows)} rows.")


def generate_sales_orders(total_orders: int = 2100, seed: int = 42):
    rng = random.Random(seed)
    start_dt = datetime(2025, 11, 1, tzinfo=timezone.utc)
    end_dt = datetime(2026, 11, 30, 23, 59, 59, tzinfo=timezone.utc)
    span_seconds = int((end_dt - start_dt).total_seconds())
    rows = []

    for order_num in range(1001, 1001 + total_orders):
        order_dt = start_dt + timedelta(seconds=rng.randint(0, span_seconds))
        product_id, unit_price = rng.choice(MASTER_PRODUCTS)
        qty = rng.randint(1, 150)

        rows.append({
            "order_id": f"ORD-{order_num}",
            "product_id": product_id,
            "order_date": order_dt.isoformat(),
            "order_quantity": qty,
            "unit_price": unit_price,
            "total_amount": round(qty * unit_price, 2),
            "customer_location": rng.choice(LOCATIONS),
            "delivery_status": rng.choices(STATUSES, weights=[75, 12, 8, 5])[0],
        })

    _push_batches("sales_orders", rows, "order_id")
    print(f"Sales orders pushed: {len(rows)} rows.")


def generate_customers_logs(total_customers: int = 280, seed: int = 42):
    rng = random.Random(seed)
    first_names = [
        "Aarav", "Ananya", "Rohan", "Priya", "Vikram", "Sneha", "Kabir", "Meera",
        "Arjun", "Neha", "Siddharth", "Pooja", "Aditya", "Riya", "Karan", "Divya",
        "Nikhil", "Tanvi", "Harsh", "Shruti", "Rahul", "Ishita", "Manish", "Nandini",
    ]
    last_names = [
        "Sharma", "Verma", "Das", "Sen", "Nair", "Iyer", "Kapoor", "Mehta",
        "Roy", "Banerjee", "Chatterjee", "Kulkarni", "Joshi", "Malhotra", "Bhat", "Patel",
    ]

    start_date = date(2026, 1, 1)
    span_days = 364
    used_names = set()
    rows = []

    for cid in range(1, total_customers + 1):
        while True:
            name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
            if name not in used_names:
                used_names.add(name)
                break

        day = start_date + timedelta(days=rng.randint(0, span_days))
        ts = datetime(
            day.year,
            day.month,
            day.day,
            rng.randint(9, 21),
            rng.randint(0, 59),
            rng.randint(0, 59),
            tzinfo=timezone.utc,
        )

        rows.append({
            "customer_id": cid,
            "customer_name": name,
            "customer_location": rng.choice(CITIES),
            "created_date": day.isoformat(),
            "month_name": day.strftime("%B %Y"),
            "timestamp": ts.isoformat(),
        })

    _push_batches("customers_logs", rows, "customer_id")
    print(f"Customers pushed: {len(rows)} rows.")


def run_all_generators():
    generate_inventory_logs()
    generate_sales_orders()
    generate_customers_logs()


if __name__ == "__main__":
    run_all_generators()
