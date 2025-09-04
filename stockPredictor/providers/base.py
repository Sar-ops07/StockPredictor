from abc import ABC, abstractmethod
import pandas as pd
from typing import Optional

class PriceDataProvider(ABC):
    @abstractmethod
    def get_stock_data(self, symbol: str, start: Optional[str] = None, end: Optional[str] = None, period: str = "5y") -> Optional[pd.DataFrame]:
        """Return OHLCV DataFrame indexed by DatetimeIndex with a 'Close' column, or None if unavailable."""
        raise NotImplementedError
