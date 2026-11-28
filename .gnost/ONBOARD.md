# school-fees-management-system — Project Onboarding Guide

_Generated automatically by <a href='https://gnost.readthedocs.io'>GNOST</a>._

## Project Overview

- **Root:** `/Users/mohdzain/Documents/GitHub/school-fees-management-system`
- **Languages:** python (10), javascript (4)
- **Framework:** Flask

## Summary Table

| Language | Files | LOC |
|---|---:|---:|
| JavaScript | 4 | 462 |
| Python | 14 | 1078 |

## Stats Table

| Language | Files | Code | Comments | Blanks | LOC |
|---|---:|---:|---:|---:|---:|
| JavaScript | 4 | 409 | 2 | 51 | 462 |
| Python | 14 | 858 | 0 | 220 | 1078 |

## Get it running

_Read from this project's own files. Each line names its source; nothing is guessed._

**Prerequisites**

- Python >=3.11 _(pyproject.toml)_

**Install**

- `pip install -e .` _(pyproject.toml)_
- `pip install -e ".[dev]"` _(pyproject.toml)_
- `make install` _(Makefile)_

**Run**

- `make run` _(Makefile)_

**Test**

- `pytest` _(pyproject.toml)_
- `make test` _(Makefile)_
- `make check` _(Makefile)_

## Entry Points

- `fees/__init__.py` — Flask app initialization
- `seed.py` — __main__ guard

## Routes

17 endpoints found. Each row is a URL and the code that handles it.

| Method | Path | Handler | File |
|---|---|---|---|
| GET | `/` | `landing` | `fees/reports.py:18` |
| GET | `/api/students` | `students` | `fees/api.py:25` |
| POST | `/api/students/<int:student_id>/payments` | `add_payment` | `fees/api.py:32` |
| GET | `/api/summary` | `summary` | `fees/api.py:52` |
| GET | `/classes` | `index` | `fees/classes.py:19` |
| POST | `/classes` | `create` | `fees/classes.py:25` |
| POST | `/classes/<int:class_id>/delete` | `delete` | `fees/classes.py:49` |
| GET | `/dashboard` | `dashboard` | `fees/reports.py:25` |
| GET | `/payments` | `index` | `fees/payments.py:19` |
| POST | `/payments/<int:student_id>` | `create` | `fees/payments.py:28` |
| GET | `/students` | `index` | `fees/students.py:63` |
| GET | `/students/<int:student_id>` | `detail` | `fees/students.py:105` |
| POST | `/students/<int:student_id>/delete` | `delete` | `fees/students.py:140` |
| GET | `/students/<int:student_id>/edit` | `edit` | `fees/students.py:112` |
| POST | `/students/<int:student_id>/edit` | `edit` | `fees/students.py:112` |
| GET | `/students/new` | `create` | `fees/students.py:77` |
| POST | `/students/new` | `create` | `fees/students.py:77` |

## Execution Flow (High Level)

- `fees/__init__.py` → `fees/api.py`
- `fees/__init__.py` → `fees/classes.py`
- `fees/__init__.py` → `fees/models.py`
- `fees/__init__.py` → `fees/payments.py`
- `fees/__init__.py` → `fees/reports.py`

_(2 additional paths omitted for clarity.)_

## Function-level Flow

What each entry point calls, function by function (Python only; calls through other objects such as `self.client.send()` are not followed). Full diagrams: [function-flow.md](flow/function-flow.md).

### `GET /students/new` → `create`

`fees/students.py:77`

- `_all_classes` (`fees/students.py:26`)
- `_apply_form` (`fees/students.py:31`)
  - `make_roll_no` (`fees/services.py:48`)
    - `parse_amount` (`fees/services.py:34`)
  - `roll_no_taken` (`fees/services.py:56`)
  - `parse_amount` (`fees/services.py:34`) _(shown above)_
  - `format_inr` (`fees/services.py:15`)
- `parse_amount` (`fees/services.py:34`) _(shown above)_
- `record_payment` (`fees/services.py:64`)
  - `format_inr` (`fees/services.py:15`) _(shown above)_

### `POST /students/new` → `create`

`fees/students.py:77`

- `_all_classes` (`fees/students.py:26`)
- `_apply_form` (`fees/students.py:31`)
  - `make_roll_no` (`fees/services.py:48`)
    - `parse_amount` (`fees/services.py:34`)
  - `roll_no_taken` (`fees/services.py:56`)
  - `parse_amount` (`fees/services.py:34`) _(shown above)_
  - `format_inr` (`fees/services.py:15`)
- `parse_amount` (`fees/services.py:34`) _(shown above)_
- `record_payment` (`fees/services.py:64`)
  - `format_inr` (`fees/services.py:15`) _(shown above)_

### `GET /students/<int:student_id>/edit` → `edit`

`fees/students.py:112`

- `_all_classes` (`fees/students.py:26`)
- `_apply_form` (`fees/students.py:31`)
  - `make_roll_no` (`fees/services.py:48`)
    - `parse_amount` (`fees/services.py:34`)
  - `roll_no_taken` (`fees/services.py:56`)
  - `parse_amount` (`fees/services.py:34`) _(shown above)_
  - `format_inr` (`fees/services.py:15`)

### `POST /students/<int:student_id>/edit` → `edit`

`fees/students.py:112`

- `_all_classes` (`fees/students.py:26`)
- `_apply_form` (`fees/students.py:31`)
  - `make_roll_no` (`fees/services.py:48`)
    - `parse_amount` (`fees/services.py:34`)
  - `roll_no_taken` (`fees/services.py:56`)
  - `parse_amount` (`fees/services.py:34`) _(shown above)_
  - `format_inr` (`fees/services.py:15`)

### `POST /api/students/<int:student_id>/payments` → `add_payment`

`fees/api.py:32`

- `record_payment` (`fees/services.py:64`)
  - `format_inr` (`fees/services.py:15`)
- `parse_amount` (`fees/services.py:34`)

_...and 8 more entry points in the insights JSON (`--json`)._

## Execution Flow (Overview)

```mermaid
flowchart TD
  fees___init___py["fees/__init__.py"]
  fees_api_py["fees/api.py"]
  fees_classes_py["fees/classes.py"]
  fees_payments_py["fees/payments.py"]
  fees_reports_py["fees/reports.py"]
  fees_services_py["fees/services.py"]
  fees_students_py["fees/students.py"]
  fees___init___py -.-> fees_api_py
  fees___init___py -.-> fees_classes_py
  fees___init___py -.-> fees_payments_py
  fees___init___py -.-> fees_reports_py
  fees___init___py --> fees_services_py
  fees___init___py -.-> fees_students_py
  fees_api_py --> fees_services_py
  fees_classes_py --> fees_services_py
  fees_payments_py --> fees_services_py
  fees_reports_py --> fees_services_py
  fees_students_py --> fees_services_py
```

> Dotted arrows: imports that do not run when the module loads.

> 📌 This diagram shows the high-level execution flow.<br>For the complete flow, see [**flow/flow-full.md**](./flow/FLOW-full.md)<br>Raw Mermaid: [flow/flow-full.mmd](./flow/FLOW-full.mmd)<br>Every file and import, ungrouped (for tools and AI): [flow/flow-complete.mmd](./flow/flow-complete.mmd)<br>Interactive explorer: run `gnost open flow` (the page is `flow.html` in this folder; it is rebuilt, not committed)

## Recommended Reading Order

### Start Here

- `fees/__init__.py`

### Core Logic

- `fees/api.py`
- `fees/classes.py`
- `fees/payments.py`
- `fees/reports.py`
- `fees/services.py`
- `fees/students.py`

### Supporting / Leaf Code

- `fees/models.py`

## 📘 First Files to Read
- **`fees/__init__.py`**
  - Primary entry point into the application
- **`seed.py`**
  - Primary entry point into the application
- **`fees/api.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/classes.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/payments.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/reports.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/students.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/services.py`**
  - Core logic file referenced by multiple execution paths
- **`fees/models.py`**
  - Frequently involved in execution flow
- **`wsgi.py`**
  - Frequently involved in execution flow

## ⚠️ Caution Areas

## Change Hotspots

Files that changed most in the last 365 days (13 commits). A file that changes often and is touched by many people is where merge conflicts and regressions tend to start.

| File | Commits | Authors | Last 90 days | Lines changed | Last change |
|---|---:|---:|---:|---|---|
| `fees/__init__.py` | 2 | 1 | 2 | +57 / -4 | 2026-11-28 |
| `fees/payments.py` | 2 | 1 | 2 | +41 / -2 | 2026-11-28 |
| `fees/reports.py` | 2 | 1 | 2 | +37 / -4 | 2026-11-28 |
| `fees/services.py` | 2 | 1 | 2 | +143 / -1 | 2026-11-28 |
| `fees/students.py` | 2 | 1 | 2 | +147 / -1 | 2026-11-28 |

## Risky and Changing

_No file is both fragile to change and changing often._

## 🔁 Circular Dependencies

_No circular dependencies detected._
## Key Execution Paths

To understand specific scenarios, see the entry-based execution paths:

- 📍 [Entry-based Paths](flow/entry-paths.md)

- 🧭 [folder-based Paths](flow/folder-paths.md)

(Whole system: [flow/FLOW-full.md](flow/FLOW-full.md). For a small project it is the same as [flow/flow-complete.mmd](flow/flow-complete.mmd), every file and import; for a big one FLOW-full groups them by folder to stay readable. Interactive: `gnost open flow`.)

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.8.1. Try it on your own code: `uvx gnost onboard .`</sub>
