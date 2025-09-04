import pandas as pd
from typing import Iterable
from services.breakout_service import BreakoutService

def run_single_symbols(service: BreakoutService, symbols: Iterable[str]) -> tuple[str, pd.DataFrame]:
    rows = []
    texts = []
    for s in symbols:
        s = s.strip().upper()
        if not s:
            continue
        res = service.detect_ath_breakout(s)
        texts.append(f"{res.message}\n{'-'*50}")
        rows.append({
            "Symbol": res.Symbol,
            "StartDate": res.StartDate or "",
            "EndDate": res.EndDate or "",
            "LatestClose": res.LatestClose if res.LatestClose is not None else "",
            "ATH": res.ATH if res.ATH is not None else "",
            "ATHDate": res.ATHDate or "",
            "IsBreakout": res.is_breakout if res.is_breakout is not None else "",
        })
    df = pd.DataFrame(rows)
    return "\n".join(texts).strip(), df

def run_file_batch(service: BreakoutService, df_input: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    df = df_input.copy()
    if "Symbol" not in df.columns:
        raise ValueError("File must have a 'Symbol' column.")

    # Normalize optional dates
    if "StartDate" in df.columns:
        df["StartDate"] = pd.to_datetime(df["StartDate"], errors="coerce")
    if "EndDate" in df.columns:
        df["EndDate"] = pd.to_datetime(df["EndDate"], errors="coerce")

    rows = []
    texts = []

    for _, row in df.iterrows():
        symbol = str(row["Symbol"]).strip().upper()
        start = row["StartDate"] if "StartDate" in df.columns else pd.NaT
        end = row["EndDate"] if "EndDate" in df.columns else pd.NaT

        start_str = start.strftime("%Y-%m-%d") if pd.notna(start) else None
        end_str = end.strftime("%Y-%m-%d") if pd.notna(end) else None

        res = service.detect_ath_breakout(symbol, start_str, end_str)
        texts.append(f"{res.message}\n{'-'*50}")
        rows.append({
            "Symbol": res.Symbol,
            "StartDate": res.StartDate or "",
            "EndDate": res.EndDate or "",
            "LatestClose": res.LatestClose if res.LatestClose is not None else "",
            "ATH": res.ATH if res.ATH is not None else "",
            "ATHDate": res.ATHDate or "",
            "IsBreakout": res.is_breakout if res.is_breakout is not None else "",
        })

    results_df = pd.DataFrame(rows)
    return "\n".join(texts).strip(), results_df
