import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
from services.breakout_service import BreakoutService
from providers.yfinance_provider import YFinanceProvider
from adapters.usecases import run_file_batch
from utils.io_helpers import read_symbols_file, save_results

class FileUploadApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ATH Breakout Detector (File Upload)")
        self.root.geometry("800x750")
        self.root.configure(bg="#f4f6f9")

        self.service = BreakoutService(YFinanceProvider())
        self.results_df = pd.DataFrame()

        tk.Label(root, text="Upload CSV/Excel with Stock Symbols:", bg="#f4f6f9", font=("Arial", 14)).pack(pady=20)
        tk.Button(root, text="Upload File", font=("Arial", 12, "bold"), command=self.on_upload_file, bg="#4CAF50", fg="white", width=20).pack(pady=10)
        self.save_btn = tk.Button(root, text="Save Results", font=("Arial", 12, "bold"), command=self.on_save_results, bg="#2196F3", fg="white", width=20, state=tk.DISABLED)
        self.save_btn.pack(pady=10)

        self.text_output = tk.Text(root, font=("Arial", 12), wrap=tk.WORD, height=25, width=90, state=tk.DISABLED, bg="#ffffff")
        self.text_output.pack(pady=10)

    def on_upload_file(self):
        path = filedialog.askopenfilename(title="Select Stock File", filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")])
        if not path:
            return
        try:
            df_in = read_symbols_file(path)
            text, df_out = run_file_batch(self.service, df_in)
            self.results_df = df_out
            self.text_output.config(state=tk.NORMAL)
            self.text_output.delete("1.0", tk.END)
            self.text_output.insert(tk.END, text)
            self.text_output.config(state=tk.DISABLED)
            self.save_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process file: {e}")

    def on_save_results(self):
        if self.results_df.empty:
            messagebox.showwarning("No Data", "No results to save. Please upload a file first.")
            return

        path = filedialog.asksaveasfilename(title="Save Results", defaultextension=".csv", filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")])
        if not path:
            return
        try:
            save_results(self.results_df, path)
            messagebox.showinfo("Success", f"Results saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save results: {e}")

def main():
    root = tk.Tk()
    app = FileUploadApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
