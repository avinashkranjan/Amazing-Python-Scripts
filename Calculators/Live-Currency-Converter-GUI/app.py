import tkinter as tk
from tkinter import messagebox
import requests

# Keyless endpoint with the exchangeratesapi.io response shape (EUR-based ECB
# reference rates), so the script works without signing up for a key.
BASE_URL = "https://allratestoday.com/api/compat/exchangeratesapi/latest"


class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.configure(bg="black")

        self.amount_label = tk.Label(
            root, text="Amount:", fg="white", bg="black")
        self.amount_label.pack()

        self.amount_entry = tk.Entry(root)
        self.amount_entry.pack()

        self.from_label = tk.Label(
            root, text="From Currency:", fg="white", bg="black")
        self.from_label.pack()

        self.from_currency_entry = tk.Entry(root)
        self.from_currency_entry.pack()

        self.to_label = tk.Label(
            root, text="To Currency:", fg="white", bg="black")
        self.to_label.pack()

        self.to_currency_entry = tk.Entry(root)
        self.to_currency_entry.pack()

        self.convert_button = tk.Button(
            root, text="Convert", command=self.convert_currency)
        self.convert_button.pack()

    def get_rates(self):
        response = requests.get(url=BASE_URL, timeout=(5, 10))
        response.raise_for_status()
        data = response.json()

        rates = dict(data.get("rates") or {})
        # The base currency is not listed in "rates"; add it so EUR works too.
        rates[data.get("base", "EUR")] = 1.0
        return rates

    def get_currency(self, currency, rates):
        currency = currency.upper()
        if currency in rates.keys():

            return rates.get(currency)

        else:
            raise ValueError(f"{currency} is not a valid currency")

    def convert_currency(self):
        amount = float(self.amount_entry.get())

        from_currency = self.from_currency_entry.get()

        to_currency = self.to_currency_entry.get()

        try:
            rates = self.get_rates()
        except requests.RequestException as exc:
            messagebox.showerror(
                "Rates unavailable", f"Could not fetch exchange rates: {exc}")
            return

        try:
            from_rate = self.get_currency(from_currency, rates)
            to_rate = self.get_currency(to_currency, rates)
        except ValueError as exc:
            messagebox.showerror("Unknown currency", str(exc))
            return

        conversion = round((to_rate / from_rate) * amount, 2)

        messagebox.showinfo(
            "Conversion Result", f"{amount:.2f} ({from_currency}) is {conversion:.2f} ({to_currency})")


def main():
    app = tk.Tk()

    app.configure(bg="black")

    currency_converter = CurrencyConverterApp(app)

    app.mainloop()


if __name__ == "__main__":
    main()
