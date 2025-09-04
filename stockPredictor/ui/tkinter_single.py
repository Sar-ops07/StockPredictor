import tkinter as tk
from tkinter import messagebox
from services.breakout_service import BreakoutService
from providers.yfinance_provider import YFinanceProvider
from adapters.usecases import run_single_symbols

class SingleCheckerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ATH Breakout Detector")
        self.root.geometry("550x500")
        self.root.configure(bg="#f4f6f9")

        self.service = BreakoutService(YFinanceProvider())

        tk.Label(root, text="Enter Stock Symbols (comma-separated, e.g., TCS.NS, INFY.NS):", bg="#f4f6f9", font=("Arial", 12)).pack(pady=10)
        self.entry = tk.Entry(root, font=("Arial", 14), width=40)
        self.entry.pack(pady=5)

        frame = tk.Frame(root, bg="#f4f6f9")
        frame.pack(pady=10)

        tk.Button(frame, text="Check Breakout", font=("Arial", 12, "bold"), command=self.on_check, bg="#4CAF50", fg="white", width=15).grid(row=0, column=0, padx=5)
        tk.Button(frame, text="Clear", font=("Arial", 12, "bold"), command=self.on_clear, bg="#f44336", fg="white", width=10).grid(row=0, column=1, padx=5)

        self.text_output = tk.Text(root, font=("Arial", 12), wrap=tk.WORD, height=15, width=65, state=tk.DISABLED, bg="#ffffff")
        self.text_output.pack(pady=10)

    def on_check(self):
        raw = self.entry.get().strip().upper()
        if not raw:
            messagebox.showwarning("Input Error", "Please enter at least one stock symbol!")
            return
        symbols = [s.strip() for s in raw.split(",") if s.strip()]
        text, _ = run_single_symbols(self.service, symbols)
        self.text_output.config(state=tk.NORMAL)
        self.text_output.delete("1.0", tk.END)
        self.text_output.insert(tk.END, text)
        self.text_output.config(state=tk.DISABLED)

    def on_clear(self):
        self.entry.delete(0, tk.END)
        self.text_output.config(state=tk.NORMAL)
        self.text_output.delete("1.0", tk.END)
        self.text_output.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = SingleCheckerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
