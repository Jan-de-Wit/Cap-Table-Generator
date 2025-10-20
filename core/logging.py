from __future__ import annotations

import json
import logging
import sys
from collections.abc import Mapping
from typing import Any


def setup_logging(level: int = logging.INFO) -> None:
    """Initialize structured logging to stdout.

    Uses a simple JSON formatter for machine-friendly logs.
    """
    root = logging.getLogger()
    root.setLevel(level)
    # Clear existing handlers to avoid duplicate logs when re-initialized.
    root.handlers.clear()

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(_JsonFormatter())
    root.addHandler(handler)


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a logger instance.

    Call setup_logging() once at program start.
    """
    return logging.getLogger(name)


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Merge in extra attributes (excluding standard ones)
        for key, value in record.__dict__.items():
            if key in {
                "name",
                "msg",
                "args",
                "levelname",
                "levelno",
                "pathname",
                "filename",
                "module",
                "exc_info",
                "exc_text",
                "stack_info",
                "lineno",
                "funcName",
                "created",
                "msecs",
                "relativeCreated",
                "thread",
                "threadName",
                "processName",
                "process",
            }:
                continue
            payload[key] = value
        return json.dumps(payload, ensure_ascii=False)


def log_with(logger: logging.Logger, message: str, **fields: Mapping[str, Any] | Any) -> None:
    """Helper to log a message with structured fields.

    Example:
        log_with(logger, "snapshot_created", snapshot_id=sid, hash=hash)
    """
    logger.info(message, extra={"fields": fields})

