# Backend testing

Backend pytest-django settings are in `backend/pytest.ini`; app tests use `tests.py` and PostgreSQL is required for row-lock behavior. Before running, confirm isolated DB host, non-production DB_NAME and distinct disposable TEST_DB_NAME. The runner can create/drop test DB. Do not use `--reuse-db` unless disposable contents are known.

Historical result reported before this review: 82 tests passed. This task did not rerun backend tests because current database target was not verified and production/intended Supabase must remain untouched. See [testing report](../../docs/quality/TESTING_REPORT.md) for evidence qualification and frontend/prototype results.
