"""Unit tests for fees.services and the derived model properties.

Covers amount parsing, roll numbers, payment rules, search and the
per-class summary maths that the dashboard and API depend on.
"""

import pytest

from fees.services import (
    ValidationError,
    class_summary,
    format_inr,
    make_roll_no,
    overall_totals,
    parse_amount,
    record_payment,
    roll_no_taken,
    search_students,
)


@pytest.mark.parametrize("raw,expected", [("500", 500), (" 42 ", 42), (7, 7)])
def test_parse_amount_accepts_whole_numbers(raw: str | int, expected: int) -> None:
    """Strings with whitespace and ints both parse."""
    assert parse_amount(raw) == expected


@pytest.mark.parametrize("raw", ["", None, "abc", "1.5", "-10", "0"])
def test_parse_amount_rejects_bad_input(raw: str | None) -> None:
    """Blanks, non-integers, negatives and zero are rejected."""
    with pytest.raises(ValidationError):
        parse_amount(raw)


def test_parse_amount_allow_zero() -> None:
    """Zero is fine when explicitly allowed."""
    assert parse_amount("0", allow_zero=True) == 0


def test_balance_is_derived_from_payments(data: dict) -> None:
    """Paid and balance come from payment rows, not stored columns."""
    assert data["asha"].paid == 4000
    assert data["asha"].balance == 16000
    assert data["neha"].balance == 0


def test_make_roll_no_and_taken(data: dict) -> None:
    """Roll numbers are grade-prefixed; uniqueness ignores the student being edited."""
    assert make_roll_no(data["c2"], "7") == "2-7"
    assert roll_no_taken("1-1")
    assert not roll_no_taken("1-1", exclude_id=data["asha"].id)
    assert not roll_no_taken("9-9")


def test_record_payment_updates_balance(data: dict) -> None:
    """A valid payment is stored and reduces the balance."""
    record_payment(data["asha"], 6000, "card", " term 2 ")
    assert data["asha"].balance == 10000
    assert data["asha"].payments[0].note == "term 2"


def test_record_payment_rejects_overpayment(data: dict) -> None:
    """Paying more than the balance raises and stores nothing."""
    with pytest.raises(ValidationError, match="exceeds"):
        record_payment(data["asha"], 16001)
    assert data["asha"].paid == 4000


def test_record_payment_rejects_unknown_method(data: dict) -> None:
    """Only known payment methods are accepted."""
    with pytest.raises(ValidationError, match="method"):
        record_payment(data["asha"], 100, "bitcoin")


def test_search_students(data: dict) -> None:
    """Search matches name, father's name and roll number, and filters by class."""
    assert [s.name for s in search_students("khan")] == ["Asha Khan"]
    assert [s.name for s in search_students("suresh")] == ["Neha Iyer"]
    assert [s.roll_no for s in search_students("2-")] == ["2-1"]
    assert len(search_students(class_id=data["c1"].id)) == 2
    assert len(search_students()) == 3


def test_class_summary_and_totals(data: dict) -> None:
    """Per-class sums are correct and empty classes are included."""
    from fees.models import SchoolClass, db

    db.session.add(SchoolClass(name="Class 3", grade=3, annual_fee=0))
    db.session.commit()
    rows = {r["name"]: r for r in class_summary()}
    assert (rows["Class 1"]["students"], rows["Class 1"]["total"]) == (2, 38000)
    assert (rows["Class 1"]["collected"], rows["Class 1"]["pending"]) == (4000, 34000)
    assert rows["Class 2"]["pending"] == 0
    assert rows["Class 3"]["students"] == 0
    totals = overall_totals(list(rows.values()))
    assert totals == {"students": 3, "total": 60000, "collected": 26000, "pending": 34000}


@pytest.mark.parametrize(
    "amount,expected",
    [(0, "₹0"), (None, "₹0"), (999, "₹999"), (1000, "₹1,000"), (123456, "₹1,23,456"),
     (12345678, "₹1,23,45,678"), (-5000, "-₹5,000")],
)  # fmt: skip
def test_format_inr(amount: int | None, expected: str) -> None:
    """Uses Indian lakh/crore grouping."""
    assert format_inr(amount) == expected
