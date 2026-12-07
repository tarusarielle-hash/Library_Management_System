# Saves and loads functions

import csv
import os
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

def load_borrowings