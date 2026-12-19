import sqlite3
import unittest

from banking import Bank, create_demo_database


class BankTests(unittest.TestCase):
    def setUp(self):
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        create_demo_database(connection)
        self.bank = Bank(connection)

    def test_month_filter_and_order(self):
        rows = self.bank.retrieve_transactions(2, 2024)
        self.assertEqual(rows["txn_id"].tolist(), list(range(2, 11)))

    def test_daily_counts_include_empty_days_and_leap_day(self):
        counts = self.bank.daily_counts(2, 2024)
        self.assertEqual(len(counts), 29)
        self.assertEqual((counts[3], counts[8], counts[29]), (0, 3, 1))
        self.assertEqual(counts.sum(), 9)

    def test_empty_month(self):
        self.assertTrue(self.bank.retrieve_transactions(4, 2024).empty)
        self.assertEqual(self.bank.daily_counts(4, 2024).sum(), 0)

    def test_invalid_month_or_year(self):
        for month, year in [(0, 2024), (13, 2024), (2, 0), (2, 10000)]:
            with self.subTest(month=month, year=year):
                with self.assertRaises(ValueError):
                    self.bank.retrieve_transactions(month, year)


if __name__ == "__main__":
    unittest.main()
