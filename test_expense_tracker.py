import os
import tempfile
import unittest

from expense_tracker import add_expense, connect, delete_expense, export_csv, list_expenses, summary


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.conn = connect(":memory:")
        add_expense(self.conn, 10, "food", "Lunch", "2026-12-01")
        add_expense(self.conn, 30, "transport", "Bus pass", "2026-12-02")
        add_expense(self.conn, 5, "food", "Snack", "2026-11-30")

    def test_list_filters_by_month_and_category(self):
        self.assertEqual(len(list_expenses(self.conn)), 3)
        self.assertEqual(len(list_expenses(self.conn, month="2026-12")), 2)
        self.assertEqual(len(list_expenses(self.conn, category="food")), 2)

    def test_summary_totals(self):
        total, rows = summary(self.conn, "2026-12")
        self.assertEqual(total, 40)
        self.assertEqual(rows[0][0], "Transport")

    def test_delete(self):
        self.assertTrue(delete_expense(self.conn, 1))
        self.assertFalse(delete_expense(self.conn, 99))

    def test_invalid_date_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.conn, 1, "food", "x", "not-a-date")

    def test_export_csv(self):
        path = os.path.join(tempfile.mkdtemp(), "out.csv")
        self.assertEqual(export_csv(self.conn, path), 3)


if __name__ == "__main__":
    unittest.main()
