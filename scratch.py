# Hash passwords for the csv file
from Library_classes import hash_password
import csv 
from datetime import date


#print("member 1:", hash_password("password125"))
#print("member 2:", hash_password("secret478"))

with open("data/members.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        member_id = int(row["member_id"])
        first_name = row["first_name"]
        last_name = row["last_name"]
        membership_status = row["membership_status"] == "True"
        registration_date = date.fromisoformat(row["registration_date"])
        email = row["email"]
        password_hash = row["password_hash"]

        print(member_id, first_name, last_name, membership_status, registration_date, email, password_hash)
        print(type(member_id), type(membership_status), type(registration_date))
