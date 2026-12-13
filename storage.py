# Saves and loads functions

import csv
from datetime import date

from Library_classes import Borrowing

BORROWINGS_FILE = "data/borrowings.csv"


def save_borrowings(borrowings):
    """Saves the record of borrowing to the csv file."""
    with open(BORROWINGS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(["borrowing_id", "member_id", "copy_id",
                         "borrow_date", "due_date", "return_date"])

        for borrowing in borrowings:

            if borrowing.return_date is None:
                end = ""
            else:
                end = borrowing.return_date.isoformat()

            writer.writerow([
                borrowing.borrowing_id,
                borrowing.member_id,
                borrowing.copy_id,
                borrowing.borrow_date.isoformat(),
                borrowing.due_date.isoformat(),
                end,
            ])


def load_borrowings(filename):
    """Return borrowing records.

    If the file is missing, return an empty list.
    If the data is damaged or invalid, raise ValueError.
    """

    borrowings = []
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                end = row["return_date"]
                borrowings.append(Borrowing(
                    int(row["borrowing_id"]),
                    int(row["member_id"]),
                    int(row["copy_id"]),
                    date.fromisoformat(row["borrow_date"]),
                    date.fromisoformat(row["due_date"]),
                    date.fromisoformat(end) if end else None,
                ))
    except FileNotFoundError:
        return []
    except KeyError as error:
        raise ValueError(
            "A required column is missing.") from error

    except ValueError as error:
        raise ValueError(
            f"A value in the data is invalid: {error}.") from error
    return borrowings
