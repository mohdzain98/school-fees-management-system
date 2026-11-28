"""Database models: classes, students and their fee payments.

A student's fee balance is never stored; it is derived from the agreed total
fee minus the sum of recorded payments, so payment history stays the source
of truth. Amounts are whole rupees.
"""

from datetime import date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Declarative base shared by all models.

    Exists so Flask-SQLAlchemy uses SQLAlchemy 2.x typed mappings.
    """


db = SQLAlchemy(model_class=Base)

PAYMENT_METHODS = ("cash", "upi", "card", "cheque")


class SchoolClass(db.Model):
    """A class (grade) such as "Class 5", with its standard annual fee.

    `grade` is the numeric prefix used when building student roll numbers.
    """

    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    grade: Mapped[int] = mapped_column(unique=True)
    annual_fee: Mapped[int]

    students: Mapped[list["Student"]] = relationship(
        back_populates="school_class", order_by="Student.roll_no"
    )


class Student(db.Model):
    """A student enrolled in one class, with an agreed total fee.

    `total_fee` can differ from the class fee (scholarships, discounts).
    """

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    father_name: Mapped[str] = mapped_column(String(100))
    aadhaar: Mapped[str] = mapped_column(String(12))
    roll_no: Mapped[str] = mapped_column(String(20), unique=True)
    total_fee: Mapped[int]
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))

    school_class: Mapped[SchoolClass] = relationship(back_populates="students")
    payments: Mapped[list["Payment"]] = relationship(
        back_populates="student",
        cascade="all, delete-orphan",
        order_by="Payment.paid_on.desc(), Payment.id.desc()",
    )

    @property
    def paid(self) -> int:
        """Sum of all payments recorded for this student."""
        return sum(p.amount for p in self.payments)

    @property
    def balance(self) -> int:
        """Amount still owed; never negative."""
        return max(self.total_fee - self.paid, 0)

    def to_dict(self) -> dict:
        """Serialise for the JSON API."""
        return {
            "id": self.id,
            "name": self.name,
            "father_name": self.father_name,
            "roll_no": self.roll_no,
            "class_id": self.class_id,
            "class_name": self.school_class.name,
            "total_fee": self.total_fee,
            "paid": self.paid,
            "balance": self.balance,
        }


class Payment(db.Model):
    """One fee payment made by a student on a given date.

    `method` is one of PAYMENT_METHODS; `note` is optional free text.
    """

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    amount: Mapped[int]
    method: Mapped[str] = mapped_column(String(10), default="cash")
    paid_on: Mapped[date] = mapped_column(default=date.today)
    note: Mapped[str] = mapped_column(String(200), default="")

    student: Mapped[Student] = relationship(back_populates="payments")

    def to_dict(self) -> dict:
        """Serialise for the JSON API."""
        return {
            "id": self.id,
            "student_id": self.student_id,
            "amount": self.amount,
            "method": self.method,
            "paid_on": self.paid_on.isoformat(),
            "note": self.note,
        }
