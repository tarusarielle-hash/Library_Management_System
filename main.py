# Library main file

from Library_classes import Member, Book, BookCopy, Borrowing, date
from storage import load_borrowings, save_borrowings, BORROWINGS_FILE

MAX_LOGIN_ATTEMPTS = 3
BORROWED = "Borrowed"


def create_sample_data():
    """Return sample books, copies and members to test the system."""
    books = [
        Book(
            1,
            "The Hunger Games",
            "Scholastic",
            "Suzanne Collins",
            "2008",
            "Dystopian"),
        Book(
            2,
            "The Sunrise of the Reaping",
            "Scholastic",
            "Suzanne Collins",
            "2025",
            "Dystopian"),
        Book(
            3,
            "Emma",
            "John Murray",
            "Jane Austen",
            "1815",
            "Romance"),
        Book(
            4,
            "Dune",
            "Chilton",
            "Frank Herbert",
            "1965",
            "Sci-Fi"),
        Book(
            5,
            "The Hobbit",
            "Allen & Uwin",
            "J.R.R. Tolkien",
            "1937",
            "Fantasy"),
    ]
    copies = {
        101: BookCopy(101, 1, "Good", "Shelf A"),
        102: BookCopy(102, 1, "Fair", "Shelf A"),
        201: BookCopy(201, 2, "New", "Shelf B"),
        301: BookCopy(301, 3, "Good", "Shelf C"),
        401: BookCopy(401, 4, "Good", "Shelf D"),
        502: BookCopy(502, 5, "Fair", "Shelf E"),
        209: BookCopy(209, 2, "New", "Shelf B"),
        501: BookCopy(501, 5, "Good", "Shelf E"),
    }
    members = {
        1: Member(1, True, "Ana", "Lee", date.today(), "ana@gmail.com",
                  "password125"),
        2: Member(2, True, "Sam", "Cruz", date.today(), "sam@gmail.com",
                  "secret478"),
    }
    return books, copies, members


def read_int(prompt):
    """Keep asking until the user types a whole number."""
    # int() will raise ValueError on strings, which catches it and asks again
    # instead of letting program crash
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a number.")


def login(members):
    """Ask for ID and password. Return the member, or None if it fails."""
    for _ in range(MAX_LOGIN_ATTEMPTS):
        # .get() returns None for an unknown ID instead of crashing.
        member = members.get(read_int("Member ID: "))
        password = input("Password: ")

        if member and member.check_password(password):
            print(f"\nWelcome, {member.first_name}!")
            return member

        print("Wrong ID or password.")
        print("Too many failed attempts.")
        return None


def search_book(books):
    """Ask for a title, author or genre and display matching books."""
    query = input("Enter a title, author, or  genre: ")
    found = False
    for book in books:
        # matches() does the checking,
        # and the printing.
        if book.matches(query):
            book.display()
            print("-" * 30)
            found = True
# Once outside the loop, the message prints once and not once per book.
    if not found:
        print("No books found.")


def show_available_copies(books, copies):
    """Print every copy that can be borrowed right now."""
    # A copy only stores book_id, co build a lookup of id -> title
    titles = {book.book_id: book.get_title() for book in books}
    print("Available copies: ")
    found = False
    for copy in copies.values():
        if copy.is_available():
            print(f" Copy {copy.copy_id}: {titles.get(copy.book_id)}"
                  f"({copy.condition}, {copy.location})")
            found = True
    if not found:
        print(" None.")


def borrow_book(member, copies, borrowings):
    """Let the member borrow a copy and create a Borrowing record."""
    copy_id = read_int("Enter the copy ID to borrow: ")
    copy = copies.get(copy_id)
    if copy is None:
        print("Copy not found.")
        return
    # The borrow_copy() function checks the membership,
    #  limit and  availabilty, and
    #  returns True if the borrow went through
    if member.borrow_copy(copy):
        # ID is the next number in the list. Dates default to today
        # and a due_date 14 days later.
        next_borrowing_id = max(
            (borrowing.borrowing_id for borrowing in borrowings),
            default=0
        ) + 1
        record = Borrowing(next_borrowing_id, member.member_id, copy_id)
        borrowings.append(record)
        print(f"Due date: {record.due_date}")
        save_borrowings(borrowings)


def restore_borrowed_books(member, copies, borrowings):
    """Restores the books that the member borrowed."""
    for record in borrowings:
        if record.return_date:
            continue
        copy = copies.get(record.copy_id)
        if copy is None:
            print(f"Copy {record.copy_id} not found.")
            continue
        copy.status = BORROWED
        copy.borrowed_by = record.member_id
        if record.member_id == member.member_id:
            member.borrowed_copies.append(copy.copy_id)


def return_book(member, copies, borrowings):
    """Let the member return a copy and show any late fine."""
    copy_id = read_int("Enter the copy ID to return: ")
    copy = copies.get(copy_id)
    if copy is None:
        print("Copy not found.")
        return
    # The function stops here if the member did not borrow this copy.
    if not member.return_copy(copy):
        return

    for record in borrowings:
        if (record.copy_id == copy_id
                and record.member_id == member.member_id
                and record.return_date is None):
            record.record_return()
            fine = record.calculate_fine()
            if fine > 0:
                print(f"Late fine: ${fine:.2f}")
            break
        # only one record can match, so this stops the loop from looking
    save_borrowings(borrowings)


def show_my_borrowings(member, borrowings):
    """Print the member's current loans with days remaining. """
    # Only shows the books that the member has not returned yet.
    current = [b for b in borrowings
               if b.member_id == member.member_id and b.return_date is None]
    if not current:
        print("No borrowing copies")
        return
    for record in current:
        if record.days_overdue() > 0:
            status = f"OVERDUE by {record.days_overdue()} day(s)"
        else:
            remaining = (record.due_date - date.today()).days
            status = f"{remaining} day(s) left"
        print(f"Copy {record.copy_id}: due {record.due_date} ({status})")


def main():
    """Run the Library menu."""
    books, copies, members = create_sample_data()
    # Starts empty. A record will be added each time a copy is borrowed.
    borrowings = []
    try:
        borrowings = load_borrowings(BORROWINGS_FILE)
    except ValueError as error:
        print(error)
        return

    member = login(members)
    if member is None:
        return  # failed login, so the program ends here
    restore_borrowed_books(member, copies, borrowings)

    # Keep showing the menu until the user chooses Quit
    while True:
        print("\n1. Search books")
        print("2. Show available copies")
        print("3. Borrow a copy")
        print("4. Return a copy")
        print("5. My borrowed copies")
        print("6. Quit")
        # The menu choice is text, so compare against "1", "2" and so on.
        choice = input("Choose an option: ").strip()

        if choice == "1":
            search_book(books)
        elif choice == "2":
            show_available_copies(books, copies)
        elif choice == "3":
            borrow_book(member, copies, borrowings)
        elif choice == "4":
            return_book(member, copies, borrowings)
        elif choice == "5":
            show_my_borrowings(member, borrowings)
        elif choice == "6":
            print("Goodbye!")
            break  # leaves the while loop, which ends the program
        else:
            print("Invalid option. Please choose 1-6.")


# Runs main() only when this file is started directly
# not when another file imports it.
if __name__ == "__main__":
    main()
