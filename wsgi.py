"""WSGI entry point for the school fees app.

Used by `flask --app wsgi run` during development and by production
servers such as gunicorn (`gunicorn wsgi:app`). Configuration comes from
environment variables; see fees.create_app.
"""

from fees import create_app

app = create_app()
