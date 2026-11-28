"""Payments blueprint: payment ledger and the no-JS payment form handler.

The student page posts here when JavaScript is off; with JS on,
static/js/payments.js uses POST /api/students/<id>/payments instead.
Both paths go through services.record_payment.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import select
from werkzeug.wrappers import Response

from fees.models import Payment, Student, db
from fees.services import ValidationError, format_inr, parse_amount, record_payment

bp = Blueprint("payments", __name__, url_prefix="/payments")


@bp.get("/")
def index() -> str:
    """List all payments, newest first."""
    payments = db.session.scalars(
        select(Payment).order_by(Payment.paid_on.desc(), Payment.id.desc())
    )
    return render_template("payments/list.html", payments=list(payments))


@bp.post("/<int:student_id>")
def create(student_id: int) -> Response:
    """Record a payment from the student page form, then redirect back to it."""
    student = db.get_or_404(Student, student_id)
    try:
        amount = parse_amount(request.form.get("amount"))
        record_payment(
            student, amount, request.form.get("method", "cash"), request.form.get("note", "")
        )
        flash(f"Recorded {format_inr(amount)} payment.", "success")
    except ValidationError as err:
        flash(str(err), "danger")
    return redirect(url_for("students.detail", student_id=student.id))
