from datetime import datetime, date
from typing import Tuple

def validate_dates(start_date: str, end_date: str) -> Tuple[str, str]:
    """Validate YYYY-MM-DD strings; return ISO strings; raise ValueError if invalid or start>=end."""
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    if start >= end:
        raise ValueError("Start date must be before end date.")
    return start.isoformat(), end.isoformat()
