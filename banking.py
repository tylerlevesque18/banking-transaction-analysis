"""List monthly bank transactions and chart daily counts using the original course transactions."""

import argparse
import calendar
from contextlib import closing
from pathlib import Path
import sqlite3

import pandas as pd


def load_course_data(connection):
    """Load the original transaction table from the course database export."""
    source = Path(__file__).with_name("transactions.sql")
    connection.executescript(source.read_text(encoding="utf-8"))


def get_transactions(connection, month, year):
    """Return matching rows in date and ID order."""
    if not (1 <= month <= 12 and 1 <= year <= 9999):
        raise ValueError("Use a month from 1 to 12 and a year from 1 to 9999.")
    return pd.read_sql_query(
        """SELECT txn_id, txn_date, txn_type_cd, amount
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
        load_course_data(connection)
        bank = Bank(connection)
        try:
            data = bank.retrieve_transactions(args.month, args.year)
        except ValueError as exc:
            parser.error(str(exc))

        if data.empty:
            print("No transactions found for that month.")
            return

        print(data.to_string(index=False))
        print(f"\n{len(data)} transactions")
        bank.plot_transactions(args.month, args.year, args.output)
        print(f"Chart saved to {args.output}")


if __name__ == "__main__":
    main()
