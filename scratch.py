from storage import load_borrowings

loans = load_borrowings("data/borrowings.csv")
print(len(loans))
for loan in loans:
    print(loan.borrowing_id, loan.copy_id, loan.return_date)
