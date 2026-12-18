# Expense Tracker CLI

A command-line expense tracker built with **Python** and **SQLite**. Add expenses, filter them by month or category, see where your money goes, and export everything to CSV. It uses only the Python standard library.

## Features
- Add, list and delete expenses
- Filter by month (`--month 2026-12`) or category
- Summary with total and percentage per category
- Export to CSV (opens in Excel or Google Sheets)
- Data saved in a local SQLite database (`expenses.db`)
- Input checks: positive amounts only, valid dates
- Unit tests included

## Getting started
Requires Python 3.8 or newer.

```bash
git clone https://github.com/salma-jambir/expense-tracker-cli.git
cd expense-tracker-cli

python expense_tracker.py add 12.50 food "Lunch"
python expense_tracker.py add 30 transport "Bus pass" --date 2026-12-02
python expense_tracker.py list
python expense_tracker.py list --month 2026-12 --category food
python expense_tracker.py summary
python expense_tracker.py delete 1
python expense_tracker.py export expenses.csv
```

## Run the tests
```bash
python -m unittest -v
```

## Database design
One table, `expenses`, with columns `id`, `spent_on`, `amount`, `category` and `note`. Queries use parameters (`?`), which protects against SQL injection.

## What I learned
SQLite and SQL queries from Python, `argparse` sub-commands, input validation and unit testing with an in-memory database.

## Author
Salma Mohamoud, [GitHub](https://github.com/salma-jambir)
