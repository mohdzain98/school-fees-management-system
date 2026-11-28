"""Tests for the JSON API consumed by static/js/.

Covers live student search, saving payments over fetch (success and
validation errors) and the dashboard summary payload.
"""

from flask.testing import FlaskClient


def test_students_search(client: FlaskClient, data: dict) -> None:
    """Search returns matching students with derived fee fields."""
    rows = client.get("/api/students?q=asha").get_json()
    assert len(rows) == 1
    assert {k: rows[0][k] for k in ("roll_no", "class_name", "paid", "balance")} == {
        "roll_no": "1-1",
        "class_name": "Class 1",
        "paid": 4000,
        "balance": 16000,
    }


def test_students_filter_by_class(client: FlaskClient, data: dict) -> None:
    """class_id narrows results."""
    rows = client.get(f"/api/students?class_id={data['c2'].id}").get_json()
    assert [r["name"] for r in rows] == ["Neha Iyer"]


def test_add_payment(client: FlaskClient, data: dict) -> None:
    """A valid payment returns 201 with the updated student totals."""
    resp = client.post(
        f"/api/students/{data['asha'].id}/payments",
        json={"amount": 6000, "method": "card", "note": "Term 2"},
    )
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["payment"]["amount"] == 6000
    assert body["student"]["balance"] == 10000


def test_add_payment_errors(client: FlaskClient, data: dict) -> None:
    """Bad amounts and overpayments return 400 with a message."""
    url = f"/api/students/{data['asha'].id}/payments"
    assert client.post(url, json={"amount": "abc"}).status_code == 400
    resp = client.post(url, json={"amount": 999999})
    assert resp.status_code == 400 and "exceeds" in resp.get_json()["error"]
    assert client.post(url, data="not json").status_code == 400
    assert client.post("/api/students/999/payments", json={"amount": 1}).status_code == 404


def test_summary(client: FlaskClient, data: dict) -> None:
    """Summary includes per-class rows and overall totals."""
    body = client.get("/api/summary").get_json()
    assert [c["name"] for c in body["classes"]] == ["Class 1", "Class 2"]
    assert body["totals"] == {"students": 3, "total": 60000, "collected": 26000, "pending": 34000}
