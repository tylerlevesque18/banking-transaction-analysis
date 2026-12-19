# Banking Transaction Analysis

How many transactions did a bank process each day of a selected month? This Python and SQL project lists the month's transactions and charts the daily counts.

## Run the demo

Use Python 3.10 or newer. The demo creates an in-memory SQLite database with fictional transactions, so you don't need a server, login, or database download.

```bash
python -m pip install -r requirements.txt
python banking.py 2 2024
python -m unittest -v
```

The February demo returns **9 transactions** and saves `daily-transactions.png`. February 8 has the most activity (3 transactions). The chart shows zero-activity days and includes February 29.

![Bar chart showing nine fictional February 2024 transactions. The busiest day is February 8 with three transactions.](examples/february-2024.png)

## Jupyter notebook

Open [the runnable notebook](banking-transactions.ipynb) to step through the query and chart. Install the packages in `requirements.txt` plus `jupyterlab` and `ipykernel`, then open the notebook from the repository root and choose **Run All**.

## How it works

- **SQLite:** a parameterized SQL query retrieves only the selected month and year.
- **pandas:** turns query results into a table and counts transactions by calendar day.
- **Matplotlib:** saves a bar chart for the full month, including days with no activity.

Adapted from my Merrimack College Python and SQL course project. The portfolio version keeps the original query-and-chart workflow but replaces course files with self-contained demo data.
