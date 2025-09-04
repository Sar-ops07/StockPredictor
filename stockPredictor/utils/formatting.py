from dataclasses import dataclass

@dataclass
class BreakoutResult:
    Symbol: str
    StartDate: str | None
    EndDate: str | None
    LatestClose: float | None
    ATH: float | None
    ATHDate: str | None
    is_breakout: bool | None
    message: str
    # Optional: persist days ago
    # ATHDaysAgo: int | None = None

def format_display_with_days_ago(symbol: str, latest_close: float, ath: float, days_ago_str: str, is_breakout: bool) -> str:
    if is_breakout:
        return (
            f"🚀 {symbol} is at an All-Time High! ({latest_close:.2f}) \n"
            f"ATH was {ath:.2f} ({days_ago_str})"
        )
    return (
        f"{symbol} latest close: {latest_close:.2f} \n"
        f"ATH: {ath:.2f} ({days_ago_str})"
    )
