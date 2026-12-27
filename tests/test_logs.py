import json
import logging

lazy import pytest

from shared.logs import configure_logging, redact_urls
from shared.tracing import span


def fails() -> None:
    message = "GET https://me:pw@rates.example/up?key=hidden failed"
    raise ValueError(message)


def test_a_line_carries_fields_trace_and_a_redacted_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging("INFO")
    log = logging.getLogger("test")
    with span("work") as current:
        try:
            fails()
        except ValueError:
            log.exception("rates_failed", extra={"attempt": 2, "event": "taken"})
    entry: dict[str, object] = json.loads(capsys.readouterr().err)
    assert (entry["event"], entry["level"], entry["attempt"]) == ("rates_failed", "error", 2)
    assert entry["trace_id"] == format(current.get_span_context().trace_id, "032x")
    assert "ValueError: GET https://rates.example/up failed" in str(entry["exception"])


def test_a_line_outside_a_span_has_no_trace(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("INFO")
    logging.getLogger("test").info("started")
    assert "trace_id" not in json.loads(capsys.readouterr().err)


def test_a_url_that_cannot_be_read_is_dropped() -> None:
    assert redact_urls("at http://[broken?key=hidden now") == "at [redacted] now"
