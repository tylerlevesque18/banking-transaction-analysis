"""List monthly bank transactions and chart daily counts using demo data."""

import argparse
import calendar
from contextlib import closing
from pathlib import Path
import sqlite3

import pandas as pd


DEMO_ROWS = [
    (1, "2024-01-31", "Deposit", 60000),
    (2, "2024-02-01", "Withdrawal", -3200),
    (3, "2024-02-02", "Deposit", 18000),
    (4, "2024-02-02", "Withdrawal", -4500),
    (5, "2024-02-08", "Deposit", 25000),
    (6, "2024-02-08", "Withdrawal", -1800),
    (7, "2024-02-08", "Withdrawal", -5000),
    (8, "2024-02-15", "Deposit", 95000),
    (9, "2024-02-22", "Withdrawal", -7100),
    (10, "2024-02-29", "Deposit", 42500),
    (11, "2024-03-01", "Withdrawal", -2900),
    (12, "2024-03-04", "Deposit", 50000),
]


def create_demo_database(connection):
    """Create a transaction table and load fictional rows."""
    with connection:
        connection.execute(
            """CREATE TABLE "transaction" (
                txn_id INTEGER PRIMARY KEY,
                txn_date TEXT NOT NULL,
                txn_type TEXT NOT NULL,
                amount_cents INTEGER NOT NULL
            )"""
        )
        connection.executemany(
            'INSERT INTO "transaction" VALUES (?, ?, ?, ?)', DEMO_ROWS
        )


def get_transactions(connection, month, year):
    """Return matching rows in date and ID order."""
    if not (1 <= month <= 12 and 1 <= year <= 9999):
        raise ValueError("Use a month from 1 to 12 and a year from 1 to 9999.")
    return pd.read_sql_query(
        """SELECT txn_id, txn_date, txn_type, amount_cents
           FROM "transaction"
           WHERE strftime('%m', txn_date) = ?
             AND strftime('%Y', txn_date) = ?
           ORDER BY txn_date, txn_id""",
        connection,
        params=(f"{month:02d}", f"{year:04d}"),
    )


class Bank:
    """Read and chart transactions from a supplied SQLite connection."""

    def __init__(self, connection):
        self.connection = connection

    def retrieve_transactions(self, month, year):
        return get_transactions(self.connection, month, year)

    def daily_counts(self, month, year):
        data = self.retrieve_transactions(month, year)
        days = pd.to_datetime(data["txn_date"]).dt.day
        month_days = range(1, calendar.monthrange(year, month)[1] + 1)
        return days.value_counts().reindex(month_days, fill_value=0)

    def plot_transactions(self, month, year, output):
        import matplotlib.pyplot as plt
        from matplotlib.ticker import MaxNLocator

        counts = self.daily_counts(month, year)
        fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
        ax.bar(counts.index, counts.values, color="#246B91")
        ax.set(
            title=f"Daily bank transactions | {calendar.month_name[month]} {year}",
            xlabel="Day of month",
            ylabel="Transaction count",
            xticks=counts.index,
        )
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.2)
        fig.savefig(output, dpi=150)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("month", type=int, help="Month as an integer (1–12)")
    parser.add_argument("year", type=int, help="Four-digit year")
    parser.add_argument("--output", type=Path, default=Path("daily-transactions.png"))
    args = parser.parse_args()

    with closing(sqlite3.connect(":memory:")) as connection:
        create_demo_database(connection)
        bank = Bank(connection)
        try:
            data = bank.retrieve_transactions(args.month, args.year)
        except ValueError as exc:
            parser.error(str(exc))

        if data.empty:
            print("No transactions found for that month.")
            return

        view = data.assign(amount_usd=data["amount_cents"].map(
            lambda cents: f"${cents / 100:,.2f}"
        )).drop(columns="amount_cents")
        print(view.to_string(index=False))
        print(f"\n{len(data)} transactions")
        bank.plot_transactions(args.month, args.year, args.output)
        print(f"Chart saved to {args.output}")


if __name__ == "__main__":
    main()
