"""Structured logging with trace_id injection using loguru + contextvars."""

import contextvars
import sys
import uuid

from loguru import logger

trace_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "trace_id", default=""
)


def get_trace_id() -> str:
    """Get the current trace_id from context.

    Returns:
        The current trace_id, or a new UUID4 if none is set.
    """
    tid = trace_id_var.get()
    if not tid:
        tid = str(uuid.uuid4())
        trace_id_var.set(tid)
    return tid


def set_trace_id(trace_id: str) -> None:
    """Set the trace_id for the current context.

    Args:
        trace_id: The trace identifier to set.
    """
    trace_id_var.set(trace_id)


def new_trace_id() -> str:
    """Generate and set a new trace_id, returning it.

    Returns:
        The newly generated trace_id.
    """
    tid = str(uuid.uuid4())
    trace_id_var.set(tid)
    return tid


def _trace_filter(record: dict) -> None:
    """Inject trace_id into log record."""
    record["extra"]["trace_id"] = get_trace_id()


def setup_logger(
    level: str = "INFO",
    log_file: str | None = None,
    trace_enabled: bool = True,
) -> None:
    """Configure loguru logger with console and optional file output.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_file: Optional file path for log output.
        trace_enabled: Whether to inject trace_id into logs.
    """
    logger.remove()

    format_str = (
        "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
        "{extra[trace_id]} | {name}:{function}:{line} | {message}"
        if trace_enabled
        else "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}"
    )

    logger.configure(
        patcher=_trace_filter if trace_enabled else None,
    )

    logger.add(
        sys.stderr,
        format=format_str,
        level=level,
        colorize=True,
    )

    if log_file:
        logger.add(
            log_file,
            format=format_str,
            level=level,
            rotation="10 MB",
            retention="7 days",
        )
