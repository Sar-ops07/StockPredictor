import pandas as pd
from datetime import datetime
from typing import Optional
from providers.base import PriceDataProvider
from utils.formatting import BreakoutResult, format_display_with_days_ago
from utils.timing import validate_dates

class BreakoutService:
    def __init__(self, provider: PriceDataProvider):
        self.provider = provider

    def detect_ath_breakout(self, symbol: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> BreakoutResult:
        start, end = None, None
        if start_date and end_date:
            try:
                start, end = validate_dates(start_date, end_date)
            except Exception:
                start, end = None, None

        data = self.provider.get_stock_data(symbol, start=start, end=end)
        if data is None or data.empty:
            return BreakoutResult(
                Symbol=symbol, StartDate=start_date, EndDate=end_date,
                LatestClose=None, ATH=None, ATHDate=None, is_breakout=None,
                message=f"⚠️ No data found for {symbol}"
            )

        close = pd.to_numeric(data["Close"], errors="coerce").dropna()
        if close.empty:
            return BreakoutResult(
                Symbol=symbol, StartDate=start_date, EndDate=end_date,
                LatestClose=None, ATH=None, ATHDate=None, is_breakout=None,
                message=f"⚠️ No price data for {symbol}"
            )

        latest_close = float(close.iloc[-1])

        # All-time high
        ath_idx = close.idxmax()
        ath_val = float(close.loc[ath_idx])

        # Compute days ago from today
        ath_date = None
        if hasattr(ath_idx, "to_pydatetime"):
            ath_date = ath_idx.to_pydatetime().date()
        else:
            try:
                ath_date = pd.to_datetime(ath_idx).date()
            except Exception:
                ath_date = None

        today = datetime.now().date()
        if ath_date is not None:
            days_ago = (today - ath_date).days
            days_ago_str = f"{days_ago} days ago" if days_ago != 0 else "today"
            ath_date_str = ath_date.strftime("%Y-%m-%d")
        else:
            days_ago = None
            days_ago_str = "date unavailable"
            ath_date_str = ""

        is_breakout = latest_close >= ath_val
        display = format_display_with_days_ago(symbol, latest_close, ath_val, days_ago_str, is_breakout)

        return BreakoutResult(
            Symbol=symbol,
            StartDate=start_date,
            EndDate=end_date,
            LatestClose=latest_close,
            ATH=ath_val,
            ATHDate=ath_date_str,      # kept for CSV export
            is_breakout=is_breakout,
            message=display,
            # ATHDaysAgo=days_ago,     # uncomment if you add this field to BreakoutResult
        )
