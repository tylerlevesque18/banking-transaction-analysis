# Banking Transaction Analysis

Choose a month and year to list bank transactions and plot daily activity. The dataset spans 14 active months from January 2000 through December 2004.

> **Data disclaimer** — Merrimack College provided fictional banking data for this assignment. No transactions represent real customers or accounts. This version replaces the earlier demo records with all 21 transactions from the original course database, unchanged.

## Run the report

Use Python 3.10 or newer from the repository root.

```bash
python -m pip install -r requirements.txt
python banking.py 1 2000
python -m unittest -v
```

The report lists three transactions on January 15 and saves `daily-transactions.png`. Try `python banking.py 7 2003` for a second example with two transactions on July 30.

![January 2000 daily activity with three transactions on January 15 and zero on all other days](examples/january-2000.png)

## Explore the notebook

Install JupyterLab and ipykernel, then open [the notebook](banking-transactions.ipynb) and choose **Run All**. Change the month and year in the query cell to explore another period.

## How it works

- [transactions.sql](transactions.sql) contains all nine columns of the original transaction table. The standalone export omits foreign key constraints to unrelated tables and requires no login.
- [banking.py](banking.py) loads the export into an in-memory SQLite database. The Bank class uses a parameterized query to select and sort transactions.
- pandas counts transactions by day and fills gaps with zeros. Matplotlib plots the calendar month.
- [Tests](test_banking.py) cover the course dataset, query order, daily totals, leap years, empty months and invalid inputs.
