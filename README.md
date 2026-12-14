# Library_Management_System
This project shows an example of a library system that handles borrowing and return of books
### Installation and execution
Python 3.15.2- No extra packages needed
1. Clone the repository: `git https://github.com/tarusarielle-hash/Library_Management_System.git`
2. Open the project folder.
3. Run the program: `python main.py` 
### Example usage
```
Member ID: 1

Welcome, Ana!
1.Search Book
2.Show Available copies
3.Borrow a copy
4.Return a copy
5.My borrowed copies
6.Quit
Choose an option: 5
Copy 101: due 2026-12-20 (6 day(s) left)
Copy 301: due 2026-12-20 (6 day(s) left)
Copy 501: due 2026-12-23 (9 day(s) left)
```
### Key features
- Borrow and Return copies
- Borrowing records are saved between runs
- A list of available books is displayed
- Shows borrowed copies and days left to due date
### Files
- `main.py`: The menu and user input
- `library_classes.py`: the classes
- `storage.py`: the load and save functions
- `data/borrowings.csv`: the saved borrowing records
- `data/members.csv`: the saved members' details
