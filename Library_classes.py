# Library classes
"""Classes for a Library System.

This includes the Member, Book, BookCopy, and Borrowing class
"""
import hashlib
import os
import hmac
from datetime import date, timedelta

MAX_BORROWED = 5
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 20
LOAN_DAYS = 14
FINE_PER_DAY = 0.25


AVAILABLE = "Available"
BORROWED = "Borrowed"
ACTIVE = "Active"
INACTIVE = "Inactive"
SUSPENDED = "Suspended"


def hash_password(password, salt=None):
    """Return a salted hash of the password as 'salt.hash' (in hex).
    If no salt is given, a new random salt is created.
    """
    # Generate a random 16-byte salt if none is provided.
    if salt is None:
        salt = os.urandom(16)
    # Derive a password hash using pbkdf2 with sha256
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        100_000
    )
    # Store the salt and digest together in the hex format
    return f"{salt.hex()}.{digest.hex()}"


def _check_date(value, name):
    """Checks the format in which the date is written if it is correct."""
    if not isinstance(value, date):
        raise TypeError(f"{name} must be a date, e.g. date(2026, 12, 3).")
    return value


class Member:
    """A library member who can borrow and return book copies."""

    def __init__(self, member_id, membership_status, first_name, last_name,
                 registration_date, email, password):
        """This holds the attributes of a member"""
        if not isinstance(password, str) or not (
            MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH
        ):
            raise ValueError(
                f"Password must be between {MIN_PASSWORD_LENGTH} and "
                f" {MAX_PASSWORD_LENGTH} characters."
            )

        self.member_id = member_id
        self.membership_status = membership_status
        self.first_name = first_name
        self.last_name = last_name
        self.registration_date = registration_date
        self.email = email
        self.borrowed_copies = []
        self.returned_copies = []
        self.password_hash = hash_password(password)

    def check_password(self, entered_password):
        """Checks an entered password against the stored hash."""
# Reject non-text or large inputs before doing any hashing.
        if not isinstance(entered_password, str) or not (
            1 <= len(entered_password) <= MAX_PASSWORD_LENGTH
        ):
            return False
        try:
            old_salt_hex, old_digest = self.password_hash.split(".")
            old_salt = bytes.fromhex(old_salt_hex)
        except (AttributeError, ValueError):
            return False  # stored hash is missing or damaged
        new_hash = hash_password(entered_password, old_salt)
        return hmac.compare_digest(self.password_hash, new_hash)

    def is_membership_active(self):
        """Checks if the membership is active."""
        if self.membership_status == ACTIVE:
            return True
        else:
            return False

    def borrow_copy(self, book_copy):
        """Borrow a book copy for a member.
        Adds the book to the member's borrowed copies.
        Nothing changes if the check fails
        Returns:
        True if the borrow succeeded.
        False if the borrow is rejected.
        """
        if self.is_membership_active():
            print(f"Member is: {self.membership_status} ,borrowing rejected.")
            return False
        if len(self.borrowed_copies) >= MAX_BORROWED:
            print(f"Borrow limit of {MAX_BORROWED} reached.")
            return False
        if not book_copy.is_available():
            print(f"This book copy is: {book_copy.status}")
            return False
        if not book_copy.mark_borrowed(self.member_id):
            return False
        self.borrowed_copies.append(book_copy.copy_id)
        print(f"Member ID: {self.member_id} borrowed {book_copy.copy_id}.")
        return True

    def return_copy(self, book_copy):
        """Returns a borrowed book copy for member.
        Removes the book from the borrowed copies of the member.
        Nothing changes if check fails.
        Returns: 
        True if the return is successful.
        False if the return fails.
        """
        if book_copy.copy_id not in self.borrowed_copies:
            print("This book copy was not borrowed by this member.")
            return False

        self.borrowed_copies.remove(book_copy.copy_id)
        self.returned_copies.append(book_copy.copy_id)
        book_copy.status = AVAILABLE
        book_copy.borrowed_by = None
        print(f"Member ID: {self.member_id} returned {book_copy.copy_id}.")
        return True

    def get_borrowed_copies(self):
        """Checks the book copies the member borrowed."""
        if not self.borrowed_copies:
            print("No borrowed copies.")
        else:
            print("Borrowed copies: ", self.borrowed_copies)

    def check_membership_status(self, membership_status):
        """Checks the status of the member."""
        if not membership_status:
            return True
        else:
            return False

    def display_member_info(self):
        """Prints the members details"""
        print(f"Member_id:  {self.member_id}")
        print(f"Membership_status: {self.membership_status}")
        print(f"First_name:  {self.first_name}")
        print(f"Last_name:  {self.last_name}")
        print(f"Registration date:  {self.registration_date}")
        print(f"Email:  {self.email}")


class Book:
    """A book's details (title, author, etc.), not a physical copy."""
    def __init__(
            self,
            book_id,
            title,
            publisher,
            author,
            published_date,
            genre):
        if not title or not str(title).strip():
            raise ValueError("Title cannot be empty.")
        self.book_id = book_id
        self.title = str(title).strip()
        self.publisher = publisher
        self.author = author
        self.published_date = published_date
        self.genre = genre

    def search_book(self, books):
        """Searches for the book copy the member asks."""
        query = input("Enter a book title: ").strip().lower()
        found = False
        for book in books:
            if query in book.title.lower():
                book.display()
                print(" - " * 30)
                found = True
            if not found:
                print("No books found with that title.")

    def matches(self, query):
        """True if the query appears in the title,
        author or genre (any case).
        """
        if not isinstance(query, str) or not query.strip():
            return False
        q = query.strip().lower()
        fields = (self.title, str(self.author), str(self.genre))
        return any(q in field.lower() for field in fields)

    def to_dict(self):
        """Convert the book's attributes into a dictionary."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "publisher": self.publisher,
            "author": self.author,
            "published_date": str(self.published_date),
            "genre": self.genre,
        }

    def display(self):
        """Print all of the book's details."""
        print(f"Book ID:  {self.book_id}")
        print(f"Title:  {self.title}")
        print(f"Author:  {self.author}")
        print(f"Publisher:  {self.published_date}")
        print(f"Genre:  {self.genre}")

    def get_title(self):
        """Return the book title."""
        return self.title


class BookCopy:
    """A physical copy of a book."""
    def __init__(self, copy_id, book_id, condition, location,
                 status=AVAILABLE, borrowed_by=None):
        """Create a copy. New copies are available by default."""
        self.copy_id = copy_id
        self.book_id = book_id
        self.condition = condition
        self.location = location
        self.status = status
        self.borrowed_by = borrowed_by

    def is_available(self):
        """Return True if the copy can be borrowed."""
        if self.status == AVAILABLE:
            return True
        else:
            return False

    def mark_borrowed(self, member_id):
        """Record that a member has borrowed the copy."""
        if not isinstance(member_id, (int, str)) or member_id == "":
            print("A vaild member ID is required.")
            return False
        if not self.is_available():
            print("This book copy is not available.")
            return False
        self.status = BORROWED
        self.borrowed_by = member_id
        return True

    def mark_returned(self, member_id):
        """Record that a member has brought this copy back."""
        if self.status != BORROWED or self.borrowed_by != member_id:
            print("This book copy was not borrowed by this member.")
            return False
        self.status = AVAILABLE
        self.borrowed_by = None
        return True

    def update_condition(self, new_condition):
        """Change the copy's physical condition (e.g. 'Good', 'Poor')."""
        if not isinstance(new_condition, str):
            print("Condition must be text.")
            return False
        cleaned = new_condition.strip().title()
        if not cleaned:
            print("Condition cannot be empty.")
            return False
        self.condition = cleaned.title()
        return True


class Borrowing:
    """Represents the borrowing transaction in the library system."""
    def __init__(self, borrowing_id, member_id, copy_id,
                 borrow_date=None, due_date=None, return_date=None):
        today = date.today()

        borrow_date = _check_date(borrow_date or today, "borrow_date")
        due_date = _check_date(
            due_date or borrow_date +
            timedelta(
                days=LOAN_DAYS),
            "due_date")
        if borrow_date > today:
            raise ValueError("Borrow date cannot be in the future.")
        if due_date < borrow_date:
            raise ValueError("Due date cannot be before the borrow date.")
        if return_date is not None:
            _check_date(return_date, "return_date")
        self.borrowing_id = borrowing_id
        self.member_id = member_id
        self.copy_id = copy_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = return_date

    def days_overdue(self, today=None):
        """"Calculates days that have past the due date to return the book."""
        # Use today's date if no date is provided
        today = today or date.today()
        # Uses the return date if available
        end = self.return_date or today
        return max(0, (end - self.due_date).days)

    def calculate_days_remaining(self, today=None):
        """Calculate the number of days remaining before a book is due."""
        today = today or date.today()
        if not isinstance(today, date):
            print("Today must be a date.")
            return None
        if self.return_date is not None:
            return None
        return max(0, (self.due_date - today).days)

    def record_return(self, return_date=None):
        """Record the return of a borrowed book copy."""
        return_date = return_date or date.today()
        if not isinstance(return_date, date):
            print("Return date must be a date.")
            return False
        if self.return_date is not None:
            print("This borrowing was already returned.")
            return False
        if return_date < self.borrow_date:
            print("Return date cannot be before the borrow date.")
            return False
        if return_date > date.today():
            print("Return date cannot be in the future.")
            return False
        self.return_date = return_date
        return True

    def calculate_fine(self, today=None):
        """Calculates the fine for a late return of the book copy."""
        # Calculates with the number of days overdue
        # multiplied by fine per day, divided by two.
        return round(self.days_overdue(today) * FINE_PER_DAY, 2)
