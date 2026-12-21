import logging
import sys

FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def setup_logging(level: str) -> None:
    logging.basicConfig(level=level, format=FORMAT, stream=sys.stdout, force=True)
    logging.getLogger("uvicorn.access").disabled = True
