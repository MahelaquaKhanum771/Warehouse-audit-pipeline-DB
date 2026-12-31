import time
from datetime import datetime, timezone
from supabase import create_client
from config import (
    SUPABASE_URL,
    SUPABASE_KEY,
    DEFAULT_MIN_STOCK,
    DEFAULT_MAX_STOCK,
    AGENT_ID,
    BATCH_SIZE,
)

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def run_inventory_audit():
    # 1. Fetch only unaudited rows (where data_status is NULL)
    rows = (
        supabase.table("inventory_logs")
        .select("*")
        .is_("data_status", "null")
        .execute()
    ).data or []

    if not rows:
        print("No new unaudited inventory rows.")
        return

    # 2. Duplicate-audit guard: check which log_ids already exist in ai_audit_logs
    ids = [r["log_id"] for r in rows]
    existing = (
        supabase.table("ai_audit_logs")
        .select("log_id")
        .in_("log_id", ids)
        .execute()
    ).data or []
    audited_ids = {x["log_id"] for x in existing}

    # 3. Load product-specific min/max stock rules
    products = (
        supabase.table("products")
        .select("product_id, min_stock, max_stock")
        .execute()
    ).data or []
    rules = {
        p["product_id"]: {
            "min": p["min_stock"] if p.get("min_stock") is not None else DEFAULT_MIN_STOCK,
            "max": p["max_stock"] if p.get("max_stock") is not None else DEFAULT_MAX_STOCK,
        }
        for p in products
    }

    updates, audit_logs = [], []
    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.isoformat()
    created_date = now_utc.date().isoformat()
    month_name = now_utc.strftime("%B %Y")

    # 4. Validate each row without mutating raw input
    for r in rows:
        log_id = r["log_id"]
        product_id = r.get("product_id")
        raw_qty = r.get("stock_quantity_raw")
        tx_type = str(r.get("transaction_type") or "").strip().upper()
        location = str(r.get("warehouse_location") or "").strip()
        limits = rules.get(product_id, {"min": DEFAULT_MIN_STOCK, "max": DEFAULT_MAX_STOCK})

        clean_qty = raw_qty
        errors = []

        if raw_qty is None:
            clean_qty = 0
            errors.append((
                "MISSING_STOCK_QUANTITY",
                "stock_quantity_raw",
                "Raw stock quantity is NULL; defaulted to 0 for review.",
            ))
        else:
            if raw_qty < 0:
                errors.append((
                    "NEGATIVE_STOCK",
                    "stock_quantity_raw",
                    f"Stock quantity ({raw_qty}) cannot be negative.",
                ))
            if raw_qty > limits["max"]:
                clean_qty = limits["max"]
                errors.append((
                    "OVERSTOCK_BREACH",
                    "stock_quantity_raw",
                    f"Stock quantity ({raw_qty}) exceeded max ({limits['max']}); capped.",
                ))
            if raw_qty < limits["min"] and tx_type == "OUTBOUND":
                errors.append((
                    "UNDERSTOCK_BREACH",
                    "stock_quantity_raw",
                    f"Stock quantity ({raw_qty}) below min ({limits['min']}) for OUTBOUND.",
                ))
            if raw_qty == 0 and tx_type == "OUTBOUND":
                errors.append((
                    "TRANSACTION_MISMATCH",
                    "transaction_type",
                    "OUTBOUND transaction with zero stock is a logical conflict.",
                ))

        if not location.startswith("WH-"):
            errors.append((
                "LOCATION_SYNC_ERROR",
                "warehouse_location",
                f"Warehouse location ({location}) does not follow WH- standard.",
            ))

        if not errors:
            status, verification = "Clean", "Verified"
        elif any(e[0] == "OVERSTOCK_BREACH" for e in errors):
            status, verification = "Corrected_by_AI", "Need_Verification"
        else:
            status, verification = "Flagged_Anomaly", "Pending_Warehouse_Audit"

        updates.append({
            "log_id": log_id,
            "product_id": product_id,
            "stock_quantity_raw": raw_qty if raw_qty is not None else 0,
            "stock_quantity_clean": clean_qty,
            "transaction_type": tx_type or "UNKNOWN",
            "warehouse_location": location or "UNKNOWN",
            "data_status": status,
            "verification_status": verification,
            "last_updated": now_iso,
        })

        if log_id not in audited_ids:
            for error_type, column, reason in errors:
                audit_logs.append({
                    "log_id": log_id,
                    "error_type": error_type,
                    "column_flagged": column,
                    "original_value": str(raw_qty),
                    "corrected_value": str(clean_qty),
                    "verification_status": verification,
                    "reason_and_reference": reason,
                    "agent_id": AGENT_ID,
                    "created_date": created_date,
                    "month_name": month_name,
                    "timestamp": now_iso,
                })

    # 5. Batch upsert inventory updates & insert audit logs
    for j in range(0, len(updates), BATCH_SIZE):
        supabase.table("inventory_logs").upsert(
            updates[j : j + BATCH_SIZE], on_conflict="log_id"
        ).execute()
        time.sleep(0.1)

    for j in range(0, len(audit_logs), BATCH_SIZE):
        supabase.table("ai_audit_logs").insert(
            audit_logs[j : j + BATCH_SIZE]
        ).execute()
        time.sleep(0.1)

    print(f"Audit complete: {len(updates)} inventory rows processed, {len(audit_logs)} audit entries logged.")


if __name__ == "__main__":
    run_inventory_audit()
