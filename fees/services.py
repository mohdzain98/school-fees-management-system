"""Business rules shared by the HTML views and the JSON API.

Covers input parsing, roll-number building, recording payments, student
search and the per-class collection summary. Functions raise ValidationError
with a user-facing message instead of letting bad input crash a route.
"""

import re

from sqlalchemy import func, or_, select

from fees.models import PAYMENT_METHODS, Payment, SchoolClass, Student, db


def format_inr(amount: int | None) -> str:
    """Format whole rupees with Indian digit grouping, e.g. ₹12,34,500.

    Matches the en-IN formatting used by the front-end scripts.
    """
    digits = str(abs(amount or 0))
    if len(digits) > 3:
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", digits[:-3])
        digits = f"{head},{digits[-3:]}"
    return f"{'-' if (amount or 0) < 0 else ''}₹{digits}"


class ValidationError(ValueError):
    """Raised when user input breaks a business rule.

    The message is safe to show to the user as-is.
    """


def parse_amount(raw: str | int | None, field: str = "Amount", allow_zero: bool = False) -> int:
    """Parse a whole-rupee amount from form or JSON input.

    Raises ValidationError for blanks, non-numbers, negatives and (by default) zero.
    """
    try:
        value = int(str(raw).strip())
    except (TypeError, ValueError):
        raise ValidationError(f"{field} must be a whole number.") from None
    if value < 0 or (value == 0 and not allow_zero):
        raise ValidationError(f"{field} must be greater than zero.")
    return value


def make_roll_no(school_class: SchoolClass, number: str | int) -> str:
    """Build a school-wide unique roll number like "5-12" from grade and class roll.

    Raises ValidationError if the class roll is not a positive integer.
    """
    return f"{school_class.grade}-{parse_amount(number, 'Roll number')}"


def roll_no_taken(roll_no: str, exclude_id: int | None = None) -> bool:
    """Check whether another student already uses this roll number."""
    query = select(Student.id).where(Student.roll_no == roll_no)
    if exclude_id is not None:
        query = query.where(Student.id != exclude_id)
    return db.session.scalar(query) is not None


def record_payment(student: Student, amount: int, method: str = "cash", note: str = "") -> Payment:
    """Add a payment for a student and commit it.

    Raises ValidationError if the method is unknown or the amount exceeds the balance.
    """
    if method not in PAYMENT_METHODS:
        raise ValidationError(f"Payment method must be one of: {', '.join(PAYMENT_METHODS)}.")
    if amount > student.balance:
        raise ValidationError(
            f"Payment exceeds the remaining balance of {format_inr(student.balance)}."
        )
    payment = Payment(student=student, amount=amount, method=method, note=note.strip()[:200])
    db.session.add(payment)
    db.session.commit()
    return payment


def search_students(query: str = "", class_id: int | None = None) -> list[Student]:
    """Find students by partial name, father's name or roll number, optionally in one class.

    Results are ordered by class grade then roll number.
    """
    stmt = select(Student).join(SchoolClass).order_by(SchoolClass.grade, Student.roll_no)
    if query:
        like = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Student.name.ilike(like),
                Student.father_name.ilike(like),
                Student.roll_no.ilike(like),
            )
        )
    if class_id:
        stmt = stmt.where(Student.class_id == class_id)
    return list(db.session.scalars(stmt))


def class_summary() -> list[dict]:
    """Per-class totals: student count, fees due, collected and pending.

    Includes classes with no students, so new classes still show up.
    """
    paid_per_student = (
        select(Payment.student_id, func.sum(Payment.amount).label("paid"))
        .group_by(Payment.student_id)
        .subquery()
    )
    rows = db.session.execute(
        select(
            SchoolClass.id,
            SchoolClass.name,
            SchoolClass.annual_fee,
            func.count(Student.id),
            func.coalesce(func.sum(Student.total_fee), 0),
            func.coalesce(func.sum(paid_per_student.c.paid), 0),
        )
        .outerjoin(Student, Student.class_id == SchoolClass.id)
        .outerjoin(paid_per_student, paid_per_student.c.student_id == Student.id)
        .group_by(SchoolClass.id)
        .order_by(SchoolClass.grade)
    )
    return [
        {
            "id": cid,
            "name": name,
            "annual_fee": fee,
            "students": count,
            "total": total,
            "collected": collected,
            "pending": total - collected,
        }
        for cid, name, fee, count, total, collected in rows
    ]


def overall_totals(summary: list[dict]) -> dict:
    """Collapse a class summary into school-wide totals."""
    keys = ("students", "total", "collected", "pending")
    return {k: sum(row[k] for row in summary) for k in keys}
