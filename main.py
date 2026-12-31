from pipeline import run_inventory_audit
from scripts.generate_data import run_all_generators


def main():
    print("Step 1/2: Pushing raw data (inventory_logs, sales_orders, customers_logs)...")
    run_all_generators()

    print("Step 2/2: Auditing unaudited inventory_logs into ai_audit_logs...")
    run_inventory_audit()


if __name__ == "__main__":
    main()
