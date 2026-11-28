# Revamp plan — School Fees Management System

Status: **approved, in progress** · Branch: `revamp` · Nothing pushed until approved.

## Goals
- Python clearly leads the language bar; JavaScript is second (own code only, no vendored libs).
- Runs with zero setup: SQLite + seed script instead of a MySQL dump.
- Tested, linted, CI-checked, documented.

## 0. Security note (action for owner)
`app.py` hardcodes a real MySQL password and it is in public git history.
Rotate that password anywhere it is still used. History rewrite is **not** part of this plan.
New config reads from environment variables and defaults to SQLite.

## 1. Python restructure (app factory + blueprints)
```
fees/
  __init__.py   create_app(), config, db init
  models.py     SchoolClass, Student, Payment (Flask-SQLAlchemy)
  services.py   roll-number generation, balance math
  students.py   blueprint: list/search, add, edit, delete
  classes.py    blueprint: class management + fee structure
  payments.py   blueprint: record payment, history per student
  reports.py    blueprint: dashboard + per-class summary
  api.py        /api/students?q=&class=, POST /api/payments, /api/summary
seed.py         sample classes, students, payments (replaces fms.sql)
wsgi.py         entry point
```
- **"Session" renamed to "Class"** in models, routes and UI.
- Payments become rows; balance = total fee − sum(payments) → real payment history
  (old code overwrote `sub_fee`/`rem_fee`).
- `<script>alert()</script>` responses with hardcoded `127.0.0.1` URLs → `flash()` + redirects.
- Server-side validation (no crash on non-numeric input).
- `covert_rn` if-chain → mapping; `list()` no longer shadows the builtin.
- Remove `fms.sql`, `.vscode/`.
- Follows `.claude/skills/python-style` (type hints, short docstrings).

## 2. Tests
`tests/` with pytest + in-memory SQLite: models, balance math, each blueprint,
JSON API, duplicate roll number. ~20–25 tests.

## 3. Templates
`base.html` with Bootstrap 5 from CDN; templates regrouped per blueprint.

## 4. JavaScript (`static/js/`, vanilla, one commit each)
| File | Purpose | ~Lines |
|---|---|---|
| `table-filter.js` | Live search (name/roll no) + class filter via `/api/students`, debounced | 80 |
| `fee-form.js` | Live validation (positive amounts, payment ≤ balance), auto totals | 70 |
| `payments.js` | `fetch` POST payment, update row and balance without reload | 80 |
| `svg-chart.js` | Hand-built SVG donut (collected vs pending) + per-class bars from `/api/summary`; legend, `<title>` hover labels, dark-mode safe | 140 |

No Chart.js — the chart is our own code.

## 5. Repo polish
- `Makefile`: install, hooks, seed, run, test, lint, format, check.
- `pyproject.toml`: Flask, Flask-SQLAlchemy; dev: pytest, ruff, pre-commit; ruff config.
- **Fix `.pre-commit-config.yaml`**: it was copied from another project — ruff-format
  only targets `gnost|tests`; change to `fees|tests|seed.py|wsgi.py`, drop the foreign excludes.
- **Fix `.gitignore`**: drop gnost/Maven/npm entries; add `instance/`, `*.db`.
- `.github/workflows/tests.yml`: ruff + pytest on Python 3.11 and 3.12.
- `README.md`: features, screenshots (placeholders — capture after running),
  quick start (`pip install -e .[dev]` → `python seed.py` → `flask --app wsgi run`), API table, layout.
- Repo description/topics: a `gh repo edit` command for the owner to run.

## Commit order on `revamp`
1. chore: pyproject, Makefile, gitignore, pre-commit fixes
2. refactor: package + models + blueprints + seed (removes app.py, fms.sql)
3. test: pytest suite
4. feat(ui): templates refresh
5–8. feat(js): table-filter, fee-form, payments, svg-chart (one each)
9. ci + docs: workflow, README

## Out of scope
Pushing, history rewrite, authentication/login.
