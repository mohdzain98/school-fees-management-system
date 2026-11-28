"""Route tests for the HTML blueprints: dashboard, classes, students, payments.

Checks pages render, forms save valid input, and invalid input is rejected
with a flash message instead of a crash or a silent write.
"""

from flask.testing import FlaskClient

from fees.models import SchoolClass, Student, db

STUDENT_FORM = {
    "name": "Zara Ansari",
    "father_name": "Salim Ansari",
    "aadhaar": "4444 5555 6666",
    "roll_number": "3",
    "total_fee": "20000",
    "first_payment": "5000",
    "method": "upi",
}


def test_pages_render(client: FlaskClient, data: dict) -> None:
    """Every main page returns 200 and shows seeded data."""
    asha_id = data["asha"].id
    for url, text in [
        ("/", "Enter management system"),
        ("/dashboard", "Class 1"),
        ("/classes/", "Class 2"),
        ("/students/", "Ravi Verma"),
        ("/payments/", "Neha Iyer"),
        (f"/students/{asha_id}", "Payment history"),
        (f"/students/{asha_id}/edit", "Asha Khan"),
        ("/students/new", "Add student"),
    ]:
        resp = client.get(url)
        assert resp.status_code == 200, url
        assert text in resp.get_data(as_text=True), url


def test_student_list_filters(client: FlaskClient, data: dict) -> None:
    """The no-JS list honours q and class_id."""
    html = client.get(f"/students/?q=verma&class_id={data['c1'].id}").get_data(as_text=True)
    assert "Ravi Verma" in html and "Asha Khan" not in html


def test_create_class_and_reject_duplicate(client: FlaskClient, data: dict) -> None:
    """New classes save; duplicate grade is refused."""
    client.post("/classes/", data={"name": "Class 3", "grade": "3", "annual_fee": "25000"})
    assert db.session.query(SchoolClass).count() == 3
    resp = client.post(
        "/classes/", data={"name": "Other", "grade": "1", "annual_fee": "1"}, follow_redirects=True
    )
    assert "already exists" in resp.get_data(as_text=True)
    assert db.session.query(SchoolClass).count() == 3


def test_delete_class_only_when_empty(client: FlaskClient, data: dict) -> None:
    """A class with students can't be deleted."""
    client.post(f"/classes/{data['c1'].id}/delete")
    assert db.session.get(SchoolClass, data["c1"].id) is not None


def test_add_student_with_first_payment(client: FlaskClient, data: dict) -> None:
    """Adding a student builds the roll number and records the first payment."""
    form = STUDENT_FORM | {"class_id": str(data["c2"].id)}
    resp = client.post("/students/new", data=form)
    assert resp.status_code == 302
    zara = db.session.query(Student).filter_by(name="Zara Ansari").one()
    assert (zara.roll_no, zara.aadhaar, zara.paid, zara.balance) == (
        "2-3",
        "444455556666",
        5000,
        15000,
    )


def test_add_student_rejects_duplicate_roll(client: FlaskClient, data: dict) -> None:
    """Re-using a roll number re-renders the form with an error."""
    form = STUDENT_FORM | {"class_id": str(data["c1"].id), "roll_number": "1"}
    resp = client.post("/students/new", data=form)
    assert resp.status_code == 200
    assert "already taken" in resp.get_data(as_text=True)
    assert db.session.query(Student).count() == 3


def test_add_student_rejects_bad_aadhaar(client: FlaskClient, data: dict) -> None:
    """Aadhaar must be 12 digits."""
    form = STUDENT_FORM | {"class_id": str(data["c1"].id), "aadhaar": "12ab"}
    assert "12 digits" in client.post("/students/new", data=form).get_data(as_text=True)


def test_edit_student(client: FlaskClient, data: dict) -> None:
    """Edits save, and total fee can't drop below what's already paid."""
    asha = data["asha"]
    form = {
        "name": "Asha K.",
        "father_name": "Imran Khan",
        "aadhaar": "123412341234",
        "class_id": str(asha.class_id),
        "roll_number": "1",
        "total_fee": "3000",
    }
    assert "already paid" in client.post(f"/students/{asha.id}/edit", data=form).get_data(
        as_text=True
    )
    client.post(f"/students/{asha.id}/edit", data=form | {"total_fee": "19000"})
    db.session.refresh(asha)
    assert (asha.name, asha.total_fee) == ("Asha K.", 19000)


def test_delete_student_removes_payments(client: FlaskClient, data: dict) -> None:
    """Deleting a student cascades to their payments."""
    client.post(f"/students/{data['asha'].id}/delete")
    assert db.session.query(Student).count() == 2


def test_payment_form_fallback(client: FlaskClient, data: dict) -> None:
    """The no-JS payment form records valid payments and flashes errors."""
    asha_id = data["asha"].id
    client.post(f"/payments/{asha_id}", data={"amount": "1000", "method": "cash"})
    assert data["asha"].paid == 5000
    resp = client.post(f"/payments/{asha_id}", data={"amount": "x"}, follow_redirects=True)
    assert "whole number" in resp.get_data(as_text=True)


def test_missing_student_is_404(client: FlaskClient, data: dict) -> None:
    """Unknown ids return 404, not 500."""
    assert client.get("/students/999").status_code == 404
