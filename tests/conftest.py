"""Shared pytest fixtures for the school fees app.

Each test gets a fresh app backed by an in-memory SQLite database, a test
client, and a small set of known classes, students and payments, so assertions
can use exact numbers.
"""

from collections.abc import Iterator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from fees import create_app
from fees.models import Payment, SchoolClass, Student, db


@pytest.fixture
def app() -> Iterator[Flask]:
    """App with an isolated in-memory database and an active app context."""
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        yield app


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """Test client for the app fixture."""
    return app.test_client()


@pytest.fixture
def data(app: Flask) -> dict:
    """Two classes and three students; Asha has paid 4,000 of 20,000.

    Returns the created objects keyed by short names.
    """
    c1 = SchoolClass(name="Class 1", grade=1, annual_fee=20000)
    c2 = SchoolClass(name="Class 2", grade=2, annual_fee=22000)
    asha = Student(
        name="Asha Khan",
        father_name="Imran Khan",
        aadhaar="123412341234",
        roll_no="1-1",
        total_fee=20000,
        school_class=c1,
    )
    ravi = Student(
        name="Ravi Verma",
        father_name="Anil Verma",
        aadhaar="111122223333",
        roll_no="1-2",
        total_fee=18000,
        school_class=c1,
    )
    neha = Student(
        name="Neha Iyer",
        father_name="Suresh Iyer",
        aadhaar="999988887777",
        roll_no="2-1",
        total_fee=22000,
        school_class=c2,
    )
    asha.payments.append(Payment(amount=4000, method="upi"))
    neha.payments.append(Payment(amount=22000, method="cash"))
    db.session.add_all([c1, c2, asha, ravi, neha])
    db.session.commit()
    return {"c1": c1, "c2": c2, "asha": asha, "ravi": ravi, "neha": neha}
