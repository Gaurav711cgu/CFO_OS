"""
CFO-OS Shared Utilities
Common helpers used across agents, integrations, and models.
"""

import json
import hashlib
from datetime import datetime
from loguru import logger


def format_inr(amount: float) -> str:
    """Format a float as Indian Rupee string. e.g. 1500000 → '₹15,00,000'"""
    amount = int(amount)
    s = str(abs(amount))
    # Indian numbering: last 3 digits, then groups of 2
    if len(s) > 3:
        last3 = s[-3:]
        rest  = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted = ",".join(reversed(groups)) + "," + last3
    else:
        formatted = s
    sign = "-" if amount < 0 else ""
    return f"{sign}₹{formatted}"


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safe division returning default on zero denominator."""
    return numerator / denominator if denominator else default


def pct_change(old: float, new: float) -> float:
    """Calculate percentage change from old to new value."""
    return safe_divide((new - old) * 100, old)


def transaction_hash(txn: dict) -> str:
    """Generate a stable hash for a transaction (for deduplication)."""
    key = f"{txn.get('transaction_id', '')}-{txn.get('amount', 0)}-{txn.get('timestamp', '')}"
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def now_iso() -> str:
    """Return current UTC timestamp as ISO string."""
    return datetime.utcnow().isoformat() + "Z"


def load_json(path: str) -> dict | list:
    """Load and parse a JSON file safely."""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load JSON from {path}: {e}")
        return {}


def chunk_list(lst: list, size: int) -> list[list]:
    """Split a list into chunks of given size."""
    return [lst[i:i + size] for i in range(0, len(lst), size)]


def risk_color(score: float) -> str:
    """Return ANSI color code string for a risk score."""
    if score > 80:   return "\033[91m"   # red
    elif score > 60: return "\033[93m"   # yellow
    elif score > 30: return "\033[94m"   # blue
    else:            return "\033[92m"   # green


RESET = "\033[0m"
