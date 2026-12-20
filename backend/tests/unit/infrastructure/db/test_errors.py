from types import SimpleNamespace

from sqlalchemy.exc import IntegrityError

from app.infrastructure.db.errors import violated_constraint


def test_returns_constraint_name_from_driver_error(integrity_error):
    assert violated_constraint(integrity_error("uq_users_email")) == "uq_users_email"


def test_returns_none_when_driver_has_no_diagnostics():
    error = IntegrityError("INSERT ...", {}, SimpleNamespace())

    assert violated_constraint(error) is None
