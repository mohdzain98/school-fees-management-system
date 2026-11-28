"""JSON API used by the front-end scripts in static/js/.

GET /api/students for live search, POST /api/students/<id>/payments for
saving payments without a reload, and GET /api/summary for the dashboard
charts. Errors come back as {"error": message} with a 4xx status.
"""

from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue

from fees.models import Student, db
from fees.services import (
    ValidationError,
    class_summary,
    overall_totals,
    parse_amount,
    record_payment,
    search_students,
)

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.get("/students")
def students() -> ResponseReturnValue:
    """Search students by `q` and optional `class_id`."""
    found = search_students(request.args.get("q", ""), request.args.get("class_id", type=int))
    return jsonify([s.to_dict() for s in found])


@bp.post("/students/<int:student_id>/payments")
def add_payment(student_id: int) -> ResponseReturnValue:
    """Record a payment from a JSON body {amount, method, note}.

    Returns the payment and the student's updated totals, or 400 with an error.
    """
    student = db.get_or_404(Student, student_id)
    data = request.get_json(silent=True) or {}
    try:
        payment = record_payment(
            student,
            parse_amount(data.get("amount")),
            data.get("method", "cash"),
            str(data.get("note", "")),
        )
    except ValidationError as err:
        return jsonify(error=str(err)), 400
    return jsonify(payment=payment.to_dict(), student=student.to_dict()), 201


@bp.get("/summary")
def summary() -> ResponseReturnValue:
    """Per-class and overall collected vs pending totals."""
    rows = class_summary()
    return jsonify(classes=rows, totals=overall_totals(rows))
