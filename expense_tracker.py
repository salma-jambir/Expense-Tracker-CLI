"""Expense Tracker CLI: record and summarise your spending, stored in SQLite.

Examples:
    python expense_tracker.py add 12.50 Food "Lunch"
    python expense_tracker.py list --month 2026-12
    python expense_tracker.py summary
    python expense_tracker.py export expenses.csv
"""
import argparse
import csv
import sqlite3
from datetime import date

DB_FILE = "expenses.db"


def connect(db_file=DB_FILE):
    """Open the database and create the table on first use."""
    conn = sqlite3.connect(db_file)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               spent_on TEXT NOT NULL,
               amount REAL NOT NULL CHECK (amount > 0),
               category TEXT NOT NULL,
               note TEXT DEFAULT ''
           )"""
    )
    return conn


def add_expense(conn, amount, category, note="", spent_on=None):
    spent_on = spent_on or date.today().isoformat()
    date.fromisoformat(spent_on)  # raises ValueError for a bad date
    cur = conn.execute(
        "INSERT INTO expenses (spent_on, amount, category, note) VALUES (?, ?, ?, ?)",
        (spent_on, amount, category.title(), note),
    )
    conn.commit()
    return cur.lastrowid


def list_expenses(conn, month=None, category=None):
    query, params = "SELECT id, spent_on, amount, category, note FROM expenses WHERE 1=1", []
    if month:
        query += " AND substr(spent_on, 1, 7) = ?"
        params.append(month)
    if category:
        query += " AND category = ?"
        params.append(category.title())
    return conn.execute(query + " ORDER BY spent_on DESC, id DESC", params).fetchall()


def delete_expense(conn, expense_id):
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    return cur.rowcount > 0


def summary(conn, month=None):
    """Return (total, [(category, amount), ...]) sorted from highest to lowest spending."""
    where, params = ("WHERE substr(spent_on, 1, 7) = ?", [month]) if month else ("", [])
    rows = conn.execute(
        f"SELECT category, SUM(amount) FROM expenses {where} GROUP BY category ORDER BY 2 DESC",
        params,
    ).fetchall()
    return sum(amount for _, amount in rows), rows


def export_csv(conn, path):
    rows = list_expenses(conn)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "date", "amount", "category", "note"])
        writer.writerows(rows)
    return len(rows)


def print_table(rows):
    if not rows:
        print("No expenses found.")
        return
    print(f"{'ID':<4} {'Date':<11} {'Amount':>9}  {'Category':<14} Note")
    for id_, spent_on, amount, category, note in rows:
        print(f"{id_:<4} {spent_on:<11} {amount:>9.2f}  {category:<14} {note}")


def build_parser():
    parser = argparse.ArgumentParser(description="Track your expenses from the terminal.")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add an expense")
    add.add_argument("amount", type=float)
    add.add_argument("category")
    add.add_argument("note", nargs="?", default="")
    add.add_argument("--date", help="YYYY-MM-DD (default: today)")

    ls = sub.add_parser("list", help="List expenses")
    ls.add_argument("--month", help="Filter by month, e.g. 2026-12")
    ls.add_argument("--category")

    rm = sub.add_parser("delete", help="Delete an expense by id")
    rm.add_argument("id", type=int)

    sm = sub.add_parser("summary", help="Total spending by category")
    sm.add_argument("--month", help="Filter by month, e.g. 2026-12")

    ex = sub.add_parser("export", help="Export all expenses to a CSV file")
    ex.add_argument("path")
    return parser


def main():
    args = build_parser().parse_args()
    conn = connect()
    try:
        if args.command == "add":
            if args.amount <= 0:
                raise ValueError("Amount must be greater than 0.")
            new_id = add_expense(conn, args.amount, args.category, args.note, args.date)
            print(f"Added expense #{new_id}.")
        elif args.command == "list":
            print_table(list_expenses(conn, args.month, args.category))
        elif args.command == "delete":
            print("Deleted." if delete_expense(conn, args.id) else "No expense with that id.")
        elif args.command == "summary":
            total, rows = summary(conn, args.month)
            for category, amount in rows:
                share = amount / total * 100
                print(f"{category:<14} {amount:>9.2f}  {share:5.1f}%")
            print(f"{'Total':<14} {total:>9.2f}")
        elif args.command == "export":
            print(f"Exported {export_csv(conn, args.path)} expenses to {args.path}.")
    except ValueError as error:
        print(f"Error: {error}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
