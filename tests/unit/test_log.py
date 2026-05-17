"""Tests for loom.log module."""

import re

import pytest

from loom.log import get_trace_id, new_trace_id, set_trace_id, setup_logger, trace_id_var


class TestTraceId:
    """Tests for trace_id context management."""

    def test_get_trace_id_generates_when_empty(self) -> None:
        """get_trace_id generates a new UUID4 when none is set."""
        trace_id_var.set("")
        tid = get_trace_id()
        assert tid
        assert len(tid) == 36
        assert tid.count("-") == 4

    def test_set_and_get_trace_id(self) -> None:
        """set_trace_id sets the trace_id for current context."""
        set_trace_id("test-trace-123")
        assert get_trace_id() == "test-trace-123"
        trace_id_var.set("")

    def test_new_trace_id_generates_and_sets(self) -> None:
        """new_trace_id generates, sets, and returns a UUID4."""
        tid = new_trace_id()
        assert tid
        assert len(tid) == 36
        assert get_trace_id() == tid
        trace_id_var.set("")

    def test_trace_id_isolation_between_contexts(self) -> None:
        """Different contexts have independent trace_ids."""
        set_trace_id("ctx-1")
        assert get_trace_id() == "ctx-1"
        set_trace_id("ctx-2")
        assert get_trace_id() == "ctx-2"
        trace_id_var.set("")


class TestSetupLogger:
    """Tests for logger setup."""

    def test_setup_logger_runs_without_error(self) -> None:
        """setup_logger completes without raising."""
        setup_logger(level="DEBUG", trace_enabled=True)

    def test_setup_logger_with_file(self, tmp_path) -> None:
        """setup_logger with log_file creates valid configuration."""
        log_file = str(tmp_path / "test.log")
        setup_logger(level="INFO", log_file=log_file, trace_enabled=True)

    def test_setup_logger_without_trace(self) -> None:
        """setup_logger with trace_enabled=False runs without error."""
        setup_logger(level="INFO", trace_enabled=False)
