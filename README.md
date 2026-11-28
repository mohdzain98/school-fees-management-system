# School Fees Management System

[![tests](https://github.com/mohdzain98/school-fees-management-system/actions/workflows/tests.yml/badge.svg)](https://github.com/mohdzain98/school-fees-management-system/actions/workflows/tests.yml)
[![revamped](https://img.shields.io/badge/revamped-2026-1f9d6b)](docs/PLAN.md)

A small Flask app for tracking school fees: classes, students, payment history and a
dashboard of what's been collected and what's still pending.

![Landing page](docs/screenshots/landing.png)

## Features

- **Landing page** at `/`: an introduction with live headline numbers and an
  "Enter management system" button that opens the dashboard.
- **Dashboard** at `/dashboard`: school-wide totals and a donut and per-class bar chart, both hand-drawn in
  SVG with vanilla JavaScript (no chart library).
- **Students**: add, edit and delete students. Live search by name, father's name or roll
  number, with a class filter that updates as you type.
- **Payments**: every payment is its own record (amount, method, date, note), and balances
  are calculated from them. Payments save without a page reload.
- **Fee form checks**: picking a class fills in its fee, Aadhaar and amounts are checked as
  you type, and the remaining balance is shown live. The server repeats every check.
- **Works without JavaScript**: every page is server-rendered, and the scripts only add to it.
- **JSON API**: the same data the scripts use, available to other clients.

![Dashboard](docs/screenshots/dashboard.png)

| Live search | Payment without reload | Form checks |
|---|---|---|
| ![Students](docs/screenshots/students.png) | ![Payment](docs/screenshots/payment.png) | ![Add student](docs/screenshots/add-student.png) |

## Quick start

Requires Python 3.11+.

```bash
make install   # creates .venv and installs the app with dev tools
make seed      # 12 classes, ~70 students, sample payments
make run       # http://127.0.0.1:5000
```

Without `make`:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python seed.py
flask --app wsgi run --debug
```

Data is stored in `instance/fees.db` (SQLite). To use another database, set `DATABASE_URL`
to any SQLAlchemy URL. Set `SECRET_KEY` in production.

## Development

```bash
make test     # pytest
make lint     # ruff check + format check
make format   # auto-fix
make hooks    # install pre-commit hooks
make check    # what CI runs
```

CI runs lint and tests on Python 3.11 and 3.12 for every push and pull request.

## JSON API

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/students?q=&class_id=` | Search students. Each result includes `total_fee`, `paid` and `balance` |
| `POST` | `/api/students/<id>/payments` | Body `{"amount", "method", "note"}`. Returns `201` with the payment and updated student, or `400` with `{"error"}` |
| `GET` | `/api/summary` | Per-class and overall `total`, `collected` and `pending` |

`method` is one of `cash`, `upi`, `card` or `cheque`. Amounts are whole rupees.

## Project layout

```
fees/
  __init__.py    app factory and config
  models.py      SchoolClass, Student, Payment
  services.py    validation, payments, search, summaries
  reports.py     landing page and dashboard
  classes.py     class management
  students.py    student CRUD
  payments.py    payment ledger and no-JS form handler
  api.py         JSON endpoints
static/js/
  table-filter.js   live search and filter
  fee-form.js       form checks and live totals
  payments.js       payments without a page reload
  svg-chart.js      SVG donut and bar charts
templates/        Jinja templates (Bootstrap 5 via CDN)
tests/            pytest suite
seed.py           sample data
```

## License

[MIT](LICENSE)

---

> *An old project, revamped to look and work its best: same idea, done right.*
