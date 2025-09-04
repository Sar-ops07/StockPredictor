import pandas as pd
from pathlib import Path

def read_symbols_file(path: str) -> pd.DataFrame:
    p = Path(path)
    if p.suffix.lower() == ".csv":
        return pd.read_csv(p)
    if p.suffix.lower() in (".xls", ".xlsx"):
        return pd.read_excel(p)
    raise ValueError("Unsupported file type. Use CSV or Excel.")

def save_results(df: pd.DataFrame, path: str) -> None:
    p = Path(path)
    if p.suffix.lower() == ".csv":
        df.to_csv(p, index=False)
    elif p.suffix.lower() in (".xls", ".xlsx"):
        df.to_excel(p, index=False)
    else:
        raise ValueError("Unsupported save type. Use CSV or Excel.")
