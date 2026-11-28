# Function-level Flow

What each entry point calls, function by function (Python only). Dotted arrows lead to a function already drawn elsewhere in the same diagram. Calls through other objects (`self.client.send()`) are not followed.

## `GET /students/new` → `create`

`fees/students.py:77` · 8 functions

```mermaid
flowchart LR
  fees_students_py__create["create<br/>fees/students.py"]
  fees_students_py___all_classes["_all_classes<br/>fees/students.py"]
  fees_students_py___apply_form["_apply_form<br/>fees/students.py"]
  fees_services_py__make_roll_no["make_roll_no<br/>fees/services.py"]
  fees_services_py__parse_amount["parse_amount<br/>fees/services.py"]
  fees_services_py__roll_no_taken["roll_no_taken<br/>fees/services.py"]
  fees_services_py__format_inr["format_inr<br/>fees/services.py"]
  fees_services_py__record_payment["record_payment<br/>fees/services.py"]
  fees_services_py__make_roll_no --> fees_services_py__parse_amount
  fees_services_py__record_payment -.-> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__make_roll_no
  fees_students_py___apply_form -.-> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__roll_no_taken
  fees_students_py__create -.-> fees_services_py__parse_amount
  fees_students_py__create --> fees_services_py__record_payment
  fees_students_py__create --> fees_students_py___all_classes
  fees_students_py__create --> fees_students_py___apply_form
```

## `POST /students/new` → `create`

`fees/students.py:77` · 8 functions

```mermaid
flowchart LR
  fees_students_py__create["create<br/>fees/students.py"]
  fees_students_py___all_classes["_all_classes<br/>fees/students.py"]
  fees_students_py___apply_form["_apply_form<br/>fees/students.py"]
  fees_services_py__make_roll_no["make_roll_no<br/>fees/services.py"]
  fees_services_py__parse_amount["parse_amount<br/>fees/services.py"]
  fees_services_py__roll_no_taken["roll_no_taken<br/>fees/services.py"]
  fees_services_py__format_inr["format_inr<br/>fees/services.py"]
  fees_services_py__record_payment["record_payment<br/>fees/services.py"]
  fees_services_py__make_roll_no --> fees_services_py__parse_amount
  fees_services_py__record_payment -.-> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__make_roll_no
  fees_students_py___apply_form -.-> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__roll_no_taken
  fees_students_py__create -.-> fees_services_py__parse_amount
  fees_students_py__create --> fees_services_py__record_payment
  fees_students_py__create --> fees_students_py___all_classes
  fees_students_py__create --> fees_students_py___apply_form
```

## `GET /students/<int:student_id>/edit` → `edit`

`fees/students.py:112` · 7 functions

```mermaid
flowchart LR
  fees_students_py__edit["edit<br/>fees/students.py"]
  fees_students_py___all_classes["_all_classes<br/>fees/students.py"]
  fees_students_py___apply_form["_apply_form<br/>fees/students.py"]
  fees_services_py__make_roll_no["make_roll_no<br/>fees/services.py"]
  fees_services_py__parse_amount["parse_amount<br/>fees/services.py"]
  fees_services_py__roll_no_taken["roll_no_taken<br/>fees/services.py"]
  fees_services_py__format_inr["format_inr<br/>fees/services.py"]
  fees_services_py__make_roll_no --> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__make_roll_no
  fees_students_py___apply_form -.-> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__roll_no_taken
  fees_students_py__edit --> fees_students_py___all_classes
  fees_students_py__edit --> fees_students_py___apply_form
```

## `POST /students/<int:student_id>/edit` → `edit`

`fees/students.py:112` · 7 functions

```mermaid
flowchart LR
  fees_students_py__edit["edit<br/>fees/students.py"]
  fees_students_py___all_classes["_all_classes<br/>fees/students.py"]
  fees_students_py___apply_form["_apply_form<br/>fees/students.py"]
  fees_services_py__make_roll_no["make_roll_no<br/>fees/services.py"]
  fees_services_py__parse_amount["parse_amount<br/>fees/services.py"]
  fees_services_py__roll_no_taken["roll_no_taken<br/>fees/services.py"]
  fees_services_py__format_inr["format_inr<br/>fees/services.py"]
  fees_services_py__make_roll_no --> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__format_inr
  fees_students_py___apply_form --> fees_services_py__make_roll_no
  fees_students_py___apply_form -.-> fees_services_py__parse_amount
  fees_students_py___apply_form --> fees_services_py__roll_no_taken
  fees_students_py__edit --> fees_students_py___all_classes
  fees_students_py__edit --> fees_students_py___apply_form
```

## `POST /api/students/<int:student_id>/payments` → `add_payment`

`fees/api.py:32` · 4 functions

```mermaid
flowchart LR
  fees_api_py__add_payment["add_payment<br/>fees/api.py"]
  fees_services_py__record_payment["record_payment<br/>fees/services.py"]
  fees_services_py__format_inr["format_inr<br/>fees/services.py"]
  fees_services_py__parse_amount["parse_amount<br/>fees/services.py"]
  fees_api_py__add_payment --> fees_services_py__parse_amount
  fees_api_py__add_payment --> fees_services_py__record_payment
  fees_services_py__record_payment --> fees_services_py__format_inr
```

_...and 8 more entry points; see the insights JSON (`--json`)._

---

<sub>Generated by [GNOST](https://gnost.readthedocs.io) 0.8.1. Try it on your own code: `uvx gnost onboard .`</sub>
