"""Students blueprint: search, add, view, edit and delete students.

Add and edit share one form and one validation path (_apply_form). Adding a
student can also record a first payment. The list page works without JS;
static/js/table-filter.js upgrades it to live search.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import select
from werkzeug.wrappers import Response

from fees.models import PAYMENT_METHODS, SchoolClass, Student, db
from fees.services import (
    ValidationError,
    format_inr,
    make_roll_no,
    parse_amount,
    record_payment,
    roll_no_taken,
    search_students,
)

bp = Blueprint("students", __name__, url_prefix="/students")


def _all_classes() -> list[SchoolClass]:
    """All classes ordered by grade, for dropdowns."""
    return list(db.session.scalars(select(SchoolClass).order_by(SchoolClass.grade)))


def _apply_form(student: Student, form: dict) -> None:
    """Validate the student form and copy its values onto `student`.

    Raises ValidationError on missing fields, bad numbers or a taken roll number.
    """
    for field, label in (("name", "Name"), ("father_name", "Father's name")):
        if not form.get(field, "").strip():
            raise ValidationError(f"{label} is required.")
    aadhaar = form.get("aadhaar", "").replace(" ", "")
    if not (aadhaar.isdigit() and len(aadhaar) == 12):
        raise ValidationError("Aadhaar number must be 12 digits.")
    school_class = db.session.get(SchoolClass, int(form.get("class_id") or 0))
    if school_class is None:
        raise ValidationError("Choose a class.")
    roll_no = make_roll_no(school_class, form.get("roll_number"))
    if roll_no_taken(roll_no, exclude_id=student.id):
        raise ValidationError(f"Roll number {roll_no} is already taken.")
    total_fee = parse_amount(form.get("total_fee"), "Total fee", allow_zero=True)
    if student.id and total_fee < student.paid:
        raise ValidationError(
            f"Total fee can't be less than the {format_inr(student.paid)} already paid."
        )

    student.name = form["name"].strip()
    student.father_name = form["father_name"].strip()
    student.aadhaar = aadhaar
    student.school_class = school_class
    student.roll_no = roll_no
    student.total_fee = total_fee


@bp.get("/")
def index() -> str:
    """List students, filtered by optional `q` and `class_id` query params."""
    query = request.args.get("q", "")
    class_id = request.args.get("class_id", type=int)
    return render_template(
        "students/list.html",
        students=search_students(query, class_id),
        classes=_all_classes(),
        q=query,
        class_id=class_id,
    )


@bp.route("/new", methods=["GET", "POST"])
def create() -> str | Response:
    """Show the add-student form, or save it along with an optional first payment."""
    classes = _all_classes()
    if not classes:
        flash("Add a class before adding students.", "warning")
        return redirect(url_for("classes.index"))
    if request.method == "POST":
        student = Student()
        try:
            _apply_form(student, request.form)
            first_payment = parse_amount(
                request.form.get("first_payment") or 0, "First payment", allow_zero=True
            )
            if first_payment > student.total_fee:
                raise ValidationError("First payment can't be more than the total fee.")
        except ValidationError as err:
            flash(str(err), "danger")
            return render_template("students/form.html", classes=classes, form=request.form)
        db.session.add(student)
        db.session.commit()
        if first_payment:
            record_payment(student, first_payment, request.form.get("method", "cash"))
        flash(f"Added {student.name} ({student.roll_no}).", "success")
        return redirect(url_for("students.detail", student_id=student.id))
    return render_template("students/form.html", classes=classes, form={})


@bp.get("/<int:student_id>")
def detail(student_id: int) -> str:
    """Show one student's fee status, payment history and payment form."""
    student = db.get_or_404(Student, student_id)
    return render_template("students/detail.html", student=student, methods=PAYMENT_METHODS)


@bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
def edit(student_id: int) -> str | Response:
    """Show or save the edit form for an existing student."""
    student = db.get_or_404(Student, student_id)
    classes = _all_classes()
    if request.method == "POST":
        try:
            _apply_form(student, request.form)
        except ValidationError as err:
            db.session.rollback()
            flash(str(err), "danger")
            return render_template(
                "students/form.html", classes=classes, form=request.form, student=student
            )
        db.session.commit()
        flash("Changes saved.", "success")
        return redirect(url_for("students.detail", student_id=student.id))
    form = {
        "name": student.name,
        "father_name": student.father_name,
        "aadhaar": student.aadhaar,
        "class_id": str(student.class_id),
        "roll_number": student.roll_no.split("-", 1)[1],
        "total_fee": student.total_fee,
    }
    return render_template("students/form.html", classes=classes, form=form, student=student)


@bp.post("/<int:student_id>/delete")
def delete(student_id: int) -> Response:
    """Delete a student and their payment history."""
    student = db.get_or_404(Student, student_id)
    db.session.delete(student)
    db.session.commit()
    flash(f"Deleted {student.name}.", "success")
    return redirect(url_for("students.index"))
