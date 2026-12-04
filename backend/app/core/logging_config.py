import logging

from loguru import logger


class _InterceptHandler(logging.Handler):
    """Send records from the standard logging module to loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        logger.opt(depth=6, exception=record.exc_info).log(level, record.getMessage())


# The memory package logs with the standard library; show it like the app's logs.
_package_logger = logging.getLogger("agent_long_term_memory")
_package_logger.addHandler(_InterceptHandler())
_package_logger.setLevel(logging.INFO)
_package_logger.propagate = False

logger = logger
