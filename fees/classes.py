"""Classes blueprint: list, create and delete classes (grades).

Each class carries a grade number (used in roll numbers) and a standard
annual fee that pre-fills new student forms. A class can only be deleted
while it has no students.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import select
from werkzeug.wrappers import Response

from fees.models import SchoolClass, db
from fees.services import ValidationError, class_summary, parse_amount

bp = Blueprint("classes", __name__, url_prefix="/classes")


@bp.get("/")
def index() -> str:
    """List classes with their student counts and collection figures."""
    return render_template("classes/list.html", summary=class_summary())


@bp.post("/")
def create() -> Response:
    """Create a class from the inline form; flashes an error on bad or duplicate input."""
    name = request.form.get("name", "").strip()
    try:
        if not name:
            raise ValidationError("Class name is required.")
        grade = parse_amount(request.form.get("grade"), "Grade")
        fee = parse_amount(request.form.get("annual_fee"), "Annual fee", allow_zero=True)
        clash = db.session.scalar(
            select(SchoolClass).where((SchoolClass.name == name) | (SchoolClass.grade == grade))
        )
        if clash:
            raise ValidationError(f"A class with that name or grade already exists ({clash.name}).")
    except ValidationError as err:
        flash(str(err), "danger")
        return redirect(url_for("classes.index"))

    db.session.add(SchoolClass(name=name, grade=grade, annual_fee=fee))
    db.session.commit()
    flash(f"Added {name}.", "success")
    return redirect(url_for("classes.index"))


@bp.post("/<int:class_id>/delete")
def delete(class_id: int) -> Response:
    """Delete an empty class; refuses if students are still enrolled."""
    school_class = db.get_or_404(SchoolClass, class_id)
    if school_class.students:
        flash(f"{school_class.name} still has students and can't be deleted.", "danger")
    else:
        db.session.delete(school_class)
        db.session.commit()
        flash(f"Deleted {school_class.name}.", "success")
    return redirect(url_for("classes.index"))
