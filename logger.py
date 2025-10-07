import logging
from settings import LOG_LEVEL

def get_logger(name: str):
    logging.basicConfig(
        level=LOG_LEVEL,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    return logging.getLogger(name)
