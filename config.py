import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Set SUPABASE_URL and SUPABASE_KEY in your .env file.")

# Standardized warehouse codes & transaction types
WAREHOUSES = ["WH-KOL-01", "WH-MUM-02", "WH-DEL-03", "WH-BLR-04"]
TX_TYPES = ["INBOUND", "OUTBOUND", "ADJUSTMENT"]

# Fallback stock boundaries when product-specific limits are missing
DEFAULT_MIN_STOCK = 15
DEFAULT_MAX_STOCK = 500

# Audit pipeline metadata
AGENT_ID = "PYTHON_RULE_ENGINE_V2"
BATCH_SIZE = 50
