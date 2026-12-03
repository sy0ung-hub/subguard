import requests
from src.db import get_connection, init_db

API_URL = "https://api.frankfurter.app/latest?from=USD&to=EUR,GBP,JPY,CAD,AUD"

def fetch_exchange_rates():
    init_db()  # Ensure the database is initialized before fetching rates
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()  # Raise an error for bad responses
    payload = response.json()

    base = payload["base"]
    rate_date = payload["date"]
    rates = payload["rates"]

    with get_connection() as conn:
        for target_currency, rate in rates.items():
            conn.execute(
                """
                INSERT INTO exchange_rates (base_currency, currency, rate, fetched_at)
                VALUES (?, ?, ?, ?)
                """,
                (base, target_currency, rate, rate_date),
            )
            conn.commit()

        return len(rates), rate_date

if __name__ == "__main__":
    count, date_str = fetch_exchange_rates()
    print(f"Fetched {count} exchange rates on {date_str} in subguard.db")