"""Reset the database and fill it with realistic sample data.

Creates classes 1-12, a handful of students per class and a spread of
payments, so the dashboard and charts have something to show. Uses a fixed
random seed, so every run produces the same data. Run with `make seed`.
"""

import random
from datetime import date, timedelta

from fees import create_app
from fees.models import PAYMENT_METHODS, Payment, SchoolClass, Student, db

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Ananya", "Diya", "Ishaan", "Kabir", "Meera",
    "Riya", "Saanvi", "Arjun", "Zara", "Ayaan", "Fatima", "Rohan", "Priya",
]  # fmt: skip
SURNAMES = ["Sharma", "Khan", "Verma", "Gupta", "Singh", "Ansari", "Patel", "Iyer", "Das"]
FATHER_NAMES = ["Rajesh", "Imran", "Suresh", "Anil", "Farhan", "Vikram", "Manoj", "Salim"]


def seed(rng: random.Random) -> None:
    """Drop all tables, recreate them and insert sample rows.

    Each student pays between 0% and 100% of their fee in 1-4 instalments.
    """
    db.drop_all()
    db.create_all()
    start = date.today() - timedelta(days=180)

    for grade in range(1, 13):
        school_class = SchoolClass(
            name=f"Class {grade}", grade=grade, annual_fee=18000 + grade * 2000
        )
        db.session.add(school_class)
        for roll in range(1, rng.randint(4, 8) + 1):
            surname = rng.choice(SURNAMES)
            discount = rng.choice([0, 0, 0, 2000, 5000])
            student = Student(
                name=f"{rng.choice(FIRST_NAMES)} {surname}",
                father_name=f"{rng.choice(FATHER_NAMES)} {surname}",
                aadhaar="".join(str(rng.randint(0, 9)) for _ in range(12)),
                roll_no=f"{grade}-{roll}",
                total_fee=school_class.annual_fee - discount,
                school_class=school_class,
            )
            db.session.add(student)
            remaining = int(student.total_fee * rng.choice([0, 0.25, 0.5, 0.75, 1, 1]))
            for _ in range(rng.randint(1, 4)):
                if remaining <= 0:
                    break
                amount = min(remaining, rng.randrange(2000, 12001, 500))
                remaining -= amount
                student.payments.append(
                    Payment(
                        amount=amount,
                        method=rng.choice(PAYMENT_METHODS),
                        paid_on=start + timedelta(days=rng.randint(0, 180)),
                    )
                )
    db.session.commit()


if __name__ == "__main__":
    with create_app().app_context():
        seed(random.Random(42))
        print(f"Seeded {db.session.query(Student).count()} students in 12 classes.")
