#!/usr/bin/env python3
"""Simple CLI expense and budget tracker backed by a local JSON file."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

DEFAULT_DATA_FILE = Path("expenses.json")


def load_expenses(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def save_expenses(path: Path, expenses: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2)


def add_expense(
    path: Path,
    amount: float,
    category: str,
    note: str = "",
    expense_date: str | None = None,
) -> dict[str, Any]:
    if amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    expenses = load_expenses(path)
    entry = {
        "id": (expenses[-1]["id"] + 1) if expenses else 1,
        "date": expense_date or date.today().isoformat(),
        "amount": round(amount, 2),
        "category": category.strip().lower(),
        "note": note.strip(),
    }
    expenses.append(entry)
    save_expenses(path, expenses)
    return entry


def print_summary(path: Path, month: str | None = None) -> None:
    expenses = load_expenses(path)
    if month:
        expenses = [e for e in expenses if e["date"].startswith(month)]

    if not expenses:
        print("No expenses found for the selected filter.")
        return

    by_category: dict[str, float] = defaultdict(float)
    total = 0.0
    for e in expenses:
        by_category[e["category"]] += e["amount"]
        total += e["amount"]

    header = f"Summary ({month})" if month else "Summary (All Time)"
    print(f"\n{header}")
    print("-" * len(header))
    for cat, amt in sorted(by_category.items(), key=lambda x: -x[1]):
        pct = (amt / total) * 100 if total else 0
        print(f"  {cat:<15} {amt:8.2f}  ({pct:5.1f}%)")
    print("-" * len(header))
    print(f"  {'TOTAL':<15} {total:8.2f}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CLI Expense Tracker")
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Path to JSON storage file (default: expenses.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new expense")
    add_p.add_argument("amount", type=float, help="Expense amount")
    add_p.add_argument("category", type=str, help="Category (e.g., food, travel)")
    add_p.add_argument("--note", type=str, default="", help="Optional description")
    add_p.add_argument("--date", type=str, default=None, help="YYYY-MM-DD")

    sum_p = sub.add_parser("summary", help="Show spending summary")
    sum_p.add_argument("--month", type=str, default=None, help="Filter by YYYY-MM")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        entry = add_expense(args.file, args.amount, args.category, args.note, args.date)
        print(f"Added #{entry['id']}: {entry['amount']:.2f} [{entry['category']}] on {entry['date']}")
    elif args.command == "summary":
        print_summary(args.file, args.month)


if __name__ == "__main__":
    main()
this is the second update
