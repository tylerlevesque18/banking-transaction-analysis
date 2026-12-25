import sqlite3
import unittest

from banking import Bank, load_course_data


class BankTests(unittest.TestCase):
    def setUp(self):
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        load_course_data(connection)
        self.bank = Bank(connection)

    def test_month_filter_and_order(self):
        rows = self.bank.retrieve_transactions(1, 2000)
        self.assertEqual(rows["txn_id"].tolist(), [1, 2, 9])

    def test_daily_counts_include_empty_days_and_leap_day(self):
        counts = self.bank.daily_counts(1, 2000)
        self.assertEqual((counts[14], counts[15], counts[16]), (0, 3, 0))
        self.assertEqual(counts.sum(), 3)
        self.assertEqual(len(self.bank.daily_counts(2, 2004)), 29)

    def test_course_data(self):
        months = [(m, y) for y in range(2000, 2005) for m in range(1, 13)]
        sizes = [len(self.bank.retrieve_transactions(m, y)) for m, y in months]
        self.assertEqual((sum(sizes), sum(n > 0 for n in sizes)), (21, 14))
        self.assertEqual(self.bank.retrieve_transactions(7, 2003)["txn_id"].tolist(), [17, 21])

    def test_empty_month(self):
        self.assertTrue(self.bank.retrieve_transactions(4, 2004).empty)
        self.assertEqual(self.bank.daily_counts(4, 2004).sum(), 0)

    def test_invalid_month_or_year(self):
        for month, year in [(0, 2004), (13, 2004), (2, 0), (2, 10000)]:
            with self.subTest(month=month, year=year):
                with self.assertRaises(ValueError):
                    self.bank.retrieve_transactions(month, year)


if __name__ == "__main__":
    unittest.main()
