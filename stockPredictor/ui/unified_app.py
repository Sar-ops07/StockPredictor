import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd

from services.breakout_service import BreakoutService
from providers.yfinance_provider import YFinanceProvider
from utils.io_helpers import read_symbols_file, save_results


class UnifiedApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ATH Breakout Detector")
        self.root.geometry("900x780")
        self.root.configure(bg="#f4f6f9")

        # Core service (uses yfinance provider)
        self.service = BreakoutService(YFinanceProvider())

        # State
        self.results_df = pd.DataFrame()
        self.mode = tk.StringVar(value="manual")  # "manual" or "file"

        # Header: mode selection
        header = tk.Frame(root, bg="#f4f6f9")
        header.pack(fill="x", pady=10)

        tk.Label(header, text="Choose mode:", bg="#f4f6f9",
                 font=("Arial", 12, "bold")).pack(side="left", padx=10)
        tk.Radiobutton(header, text="Search manually", variable=self.mode, value="manual",
                       command=self._switch_mode, bg="#f4f6f9", font=("Arial", 11)
                       ).pack(side="left", padx=5)
        tk.Radiobutton(header, text="Upload file", variable=self.mode, value="file",
                       command=self._switch_mode, bg="#f4f6f9", font=("Arial", 11)
                       ).pack(side="left", padx=5)

        # Main container (swaps panels)
        self.container = tk.Frame(root, bg="#f4f6f9")
        self.container.pack(fill="both", expand=True, padx=10, pady=10)

        # Panels
        self.manual_panel = self._build_manual_panel(self.container)
        self.file_panel = self._build_file_panel(self.container)

        # Output area
        self.text_output = tk.Text(
            root, font=("Arial", 12), wrap=tk.WORD,
            height=20, width=110, state=tk.DISABLED, bg="#ffffff"
        )
        self.text_output.pack(pady=10)

        # Default view
        self._show_panel("manual")

    # -------------------------
    # Panel builders
    # -------------------------
    def _build_manual_panel(self, parent: tk.Frame):
        panel = tk.Frame(parent, bg="#e9f3ff", bd=1, relief="groove")

        tk.Label(
            panel,
            text="Enter Stock Symbols (comma-separated, e.g., TCS.NS, INFY.NS, AAPL):",
            bg="#e9f3ff", font=("Arial", 12)
        ).pack(pady=10, anchor="w")

        # Symbols row
        entry_frame = tk.Frame(panel, bg="#e9f3ff")
        entry_frame.pack(fill="x", padx=10, pady=(0, 6))
        self.entry_symbols = tk.Entry(entry_frame, font=("Arial", 13), width=60)
        self.entry_symbols.pack(side="left", padx=5, pady=5)

        # Dates row (optional)
        dates_frame = tk.Frame(panel, bg="#e9f3ff")
        dates_frame.pack(fill="x", padx=10, pady=(0, 6))

        tk.Label(dates_frame, text="Start Date (YYYY-MM-DD):",
                 bg="#e9f3ff", font=("Arial", 11)).pack(side="left", padx=(0, 5))
        self.entry_start = tk.Entry(dates_frame, font=("Arial", 12), width=14)
        self.entry_start.pack(side="left", padx=(0, 15))

        tk.Label(dates_frame, text="End Date (YYYY-MM-DD):",
                 bg="#e9f3ff", font=("Arial", 11)).pack(side="left", padx=(0, 5))
        self.entry_end = tk.Entry(dates_frame, font=("Arial", 12), width=14)
        self.entry_end.pack(side="left", padx=(0, 15))

        # Buttons row
        btns = tk.Frame(panel, bg="#e9f3ff")
        btns.pack(fill="x", padx=10, pady=(2, 10))

        tk.Button(
            btns, text="Run", font=("Arial", 12, "bold"),
            command=self._on_run_manual, bg="#4CAF50", fg="white", width=10
        ).pack(side="left", padx=5)

        tk.Button(
            btns, text="Clear", font=("Arial", 12, "bold"),
            command=self._clear_manual, bg="#f44336", fg="white", width=10
        ).pack(side="left", padx=5)

        return panel

    def _build_file_panel(self, parent: tk.Frame):
        panel = tk.Frame(parent, bg="#fff6e9", bd=1, relief="groove")

        tk.Label(
            panel,
            text="Upload CSV/Excel with a 'Symbol' column (optional StartDate, EndDate in YYYY-MM-DD):",
            bg="#fff6e9", font=("Arial", 12)
        ).pack(pady=10, anchor="w")

        btn_frame = tk.Frame(panel, bg="#fff6e9")
        btn_frame.pack(fill="x", padx=10)

        tk.Button(
            btn_frame, text="Choose file", font=("Arial", 12, "bold"),
            command=self._on_choose_file, bg="#4CAF50", fg="white", width=12
        ).pack(side="left", padx=5)

        self.btn_save = tk.Button(
            btn_frame, text="Save Results", font=("Arial", 12, "bold"),
            command=self._on_save_results, bg="#2196F3", fg="white",
            width=12, state=tk.DISABLED
        )
        self.btn_save.pack(side="left", padx=5)

        return panel

    # -------------------------
    # Mode switching and output
    # -------------------------
    def _switch_mode(self):
        self._show_panel(self.mode.get())

    def _show_panel(self, which: str):
        self.manual_panel.pack_forget()
        self.file_panel.pack_forget()
        if which == "manual":
            self.manual_panel.pack(fill="x", pady=5)
        else:
            self.file_panel.pack(fill="x", pady=5)
        self._clear_output()
        self.results_df = pd.DataFrame()

    def _write_output(self, text: str):
        self.text_output.config(state=tk.NORMAL)
        self.text_output.delete("1.0", tk.END)
        self.text_output.insert(tk.END, text.strip())
        self.text_output.config(state=tk.DISABLED)

    def _clear_output(self):
        self.text_output.config(state=tk.NORMAL)
        self.text_output.delete("1.0", tk.END)
        self.text_output.config(state=tk.DISABLED)

    # -------------------------
    # Actions: Manual mode
    # -------------------------
    def _on_run_manual(self):
        raw = self.entry_symbols.get().strip().upper()
        if not raw:
            messagebox.showwarning("Input Error", "Please enter at least one stock symbol!")
            return

        start_str = self.entry_start.get().strip()
        end_str = self.entry_end.get().strip()
        start_arg = start_str if start_str else None
        end_arg = end_str if end_str else None

        symbols = [s.strip() for s in raw.split(",") if s.strip()]

        rows = []
        texts = []
        for s in symbols:
            try:
                res = self.service.detect_ath_breakout(s, start_arg, end_arg)
            except Exception as e:
                texts.append(f"❌ Error for {s}: {e}\n{'-'*50}")
                continue

            texts.append(f"{res.message}\n{'-'*50}")
            rows.append({
                "Symbol": res.Symbol,
                "StartDate": res.StartDate or "",
                "EndDate": res.EndDate or "",
                "LatestClose": res.LatestClose if res.LatestClose is not None else "",
                "ATH": res.ATH if res.ATH is not None else "",
                "ATHDate": res.ATHDate or "",
                "IsBreakout": res.is_breakout if res.is_breakout is not None else "",
                # "ATHDaysAgo": res.ATHDaysAgo if hasattr(res, "ATHDaysAgo") else "",
            })

        df = pd.DataFrame(rows)
        self.results_df = df
        self._write_output("\n".join(texts).strip())
        self.btn_save.config(state=tk.NORMAL if not df.empty else tk.DISABLED)

    def _clear_manual(self):
        self.entry_symbols.delete(0, tk.END)
        self.entry_start.delete(0, tk.END)
        self.entry_end.delete(0, tk.END)
        self._clear_output()
        self.btn_save.config(state=tk.DISABLED)
        self.results_df = pd.DataFrame()

    # -------------------------
    # Actions: File mode
    # -------------------------
    def _on_choose_file(self):
        path = filedialog.askopenfilename(
            title="Select Stock File",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")]
        )
        if not path:
            return
        try:
            df_in = read_symbols_file(path)

            # Normalize date columns to datetime (strings -> datetime64; invalid -> NaT)
            for col in ("StartDate", "EndDate"):
                if col in df_in.columns:
                    df_in[col] = pd.to_datetime(df_in[col], errors="coerce")

            rows = []
            texts = []

            # Iterate rows; only strftime on scalar Timestamp (not Series/NaT)
            for _, row in df_in.iterrows():
                symbol = str(row["Symbol"]).strip().upper()

                start_ts = row["StartDate"] if "StartDate" in df_in.columns else pd.NaT
                end_ts = row["EndDate"] if "EndDate" in df_in.columns else pd.NaT

                start = start_ts.strftime("%Y-%m-%d") if pd.notna(start_ts) else None
                end = end_ts.strftime("%Y-%m-%d") if pd.notna(end_ts) else None

                res = self.service.detect_ath_breakout(symbol, start, end)
                texts.append(f"{res.message}\n{'-'*50}")
                rows.append({
                    "Symbol": res.Symbol,
                    "StartDate": res.StartDate or "",
                    "EndDate": res.EndDate or "",
                    "LatestClose": res.LatestClose if res.LatestClose is not None else "",
                    "ATH": res.ATH if res.ATH is not None else "",
                    "ATHDate": res.ATHDate or "",
                    "IsBreakout": res.is_breakout if res.is_breakout is not None else "",
                    # "ATHDaysAgo": res.ATHDaysAgo if hasattr(res, "ATHDaysAgo") else "",
                })

            df_out = pd.DataFrame(rows)
            self.results_df = df_out
            self._write_output("\n".join(texts).strip())
            self.btn_save.config(state=tk.NORMAL if not df_out.empty else tk.DISABLED)

        except Exception as e:
            # Print for console debugging and show dialog
            print("Failed to process file:", e)
            messagebox.showerror("Error", f"Failed to process file: {e}")

    def _on_save_results(self):
        if self.results_df.empty:
            messagebox.showwarning("No Data", "No results to save.")
            return

        path = filedialog.asksaveasfilename(
            title="Save Results",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")]
        )
        if not path:
            return
        try:
            save_results(self.results_df, path)
            messagebox.showinfo("Success", f"Results saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save results: {e}")


def main():
    root = tk.Tk()
    app = UnifiedApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
