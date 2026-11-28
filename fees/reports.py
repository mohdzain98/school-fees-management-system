"""Reports blueprint: the dashboard home page.

Shows school-wide fee totals, the per-class breakdown table and the
containers that static/js/svg-chart.js fills with charts from /api/summary.
Read-only; all numbers come from services.class_summary.
"""

from flask import Blueprint, render_template
from sqlalchemy import select

from fees.models import Payment, db
from fees.services import class_summary, overall_totals

bp = Blueprint("reports", __name__)


@bp.get("/")
def dashboard() -> str:
    """Render the dashboard with totals, class table and recent payments."""
    summary = class_summary()
    recent = db.session.scalars(
        select(Payment).order_by(Payment.paid_on.desc(), Payment.id.desc()).limit(5)
    )
    return render_template(
        "dashboard.html", summary=summary, totals=overall_totals(summary), recent=list(recent)
    )
