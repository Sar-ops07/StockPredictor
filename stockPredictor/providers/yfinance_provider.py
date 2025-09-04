import yfinance as yf
import pandas as pd
from typing import Optional
from .base import PriceDataProvider

class YFinanceProvider(PriceDataProvider):
    def get_stock_data(self, symbol: str, start: Optional[str] = None, end: Optional[str] = None, period: str = "5y") -> Optional[pd.DataFrame]:
        try:
            kwargs = dict(tickers=symbol, auto_adjust=False, progress=False, group_by="column")
            df = yf.download(start=start, end=end, **kwargs) if start and end else yf.download(period=period, **kwargs)
            if df is None or df.empty:
                return None

            # Normalize to have a single 'Close' column
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = ["_".join([c for c in col if c]) for col in df.columns]
                close_candidates = [c for c in df.columns if c == "Close" or c.startswith("Close")]
                if close_candidates:
                    df = df.rename(columns={close_candidates[0]: "Close"})
                elif "Adj Close" in df.columns:
                    df = df.rename(columns={"Adj Close": "Close"})
                else:
                    return None
            else:
                if "Close" not in df.columns:
                    if "Adj Close" in df.columns:
                        df = df.rename(columns={"Adj Close": "Close"})
                    else:
                        return None

            # Ensure numeric and drop NA
            df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
            df = df.dropna(subset=["Close"])
            if df.empty:
                return None

            # Ensure DatetimeIndex
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index, errors="coerce")
                df = df[~df.index.isna()]
                if df.empty:
                    return None

            return df
        except Exception:
            return None
