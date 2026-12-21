import logging

from app.core.logging import setup_logging


def test_setup_logging_sets_level_and_hides_uvicorn_access():
    setup_logging("WARNING")

    assert logging.getLogger().level == logging.WARNING
    assert logging.getLogger("uvicorn.access").disabled
