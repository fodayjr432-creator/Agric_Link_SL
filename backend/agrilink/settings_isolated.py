"""Isolated test settings.

Imports the real project settings (so environment validation still applies) but
swaps the database for an in-memory SQLite instance. This lets serializer and
pure service-logic tests run without the unavailable restored PostgreSQL
database. ``managed = False`` models are never migrated, so no application
tables are created; tests must not issue ORM queries.
"""
from agrilink.settings import *  # noqa: F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}