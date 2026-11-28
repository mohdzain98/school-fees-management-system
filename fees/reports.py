"""Reports blueprint: the public landing page and the dashboard.

The landing page at / introduces the app and links into it. /dashboard shows
fee totals, the per-class table and the chart containers that
static/js/svg-chart.js fills. Read-only; numbers come from class_summary.
"""

from flask import Blueprint, render_template
from sqlalchemy import select

from fees.models import Payment, db
from fees.services import class_summary, overall_totals

bp = Blueprint("reports", __name__)


@bp.get("/")
def landing() -> str:
    """Render the landing page with a few headline numbers."""
    summary = class_summary()
    return render_template("landing.html", totals=overall_totals(summary), class_count=len(summary))


@bp.get("/dashboard")
def dashboard() -> str:
    """Render the dashboard with totals, class table and recent payments."""
    summary = class_summary()
    recent = db.session.scalars(
        select(Payment).order_by(Payment.paid_on.desc(), Payment.id.desc()).limit(5)
    )
    return render_template(
        "dashboard.html", summary=summary, totals=overall_totals(summary), recent=list(recent)
    )
