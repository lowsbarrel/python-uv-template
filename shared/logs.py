import json
import logging
import re
import sys
from datetime import UTC, datetime
from typing import override
from urllib.parse import urlsplit, urlunsplit

from opentelemetry.trace import format_span_id, format_trace_id, get_current_span

RESERVED = frozenset(logging.makeLogRecord({}).__dict__) | {"message", "asctime"}
QUIET = ("httpx2", "httpcore2")
URL = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s\"'<>\\]+", re.IGNORECASE)


def _bare(match: re.Match[str]) -> str:
    try:
        parts = urlsplit(match[0])
    except ValueError:
        return "[redacted]"
    return urlunsplit((parts.scheme, parts.netloc.rpartition("@")[2], parts.path, "", ""))


def redact_urls(text: str) -> str:
    return URL.sub(_bare, text)


class JsonFormatter(logging.Formatter):
    @override
    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "logger": record.name,
            "event": record.getMessage(),
        }
        context = get_current_span().get_span_context()
        if context.is_valid:
            entry["trace_id"] = format_trace_id(context.trace_id)
            entry["span_id"] = format_span_id(context.span_id)
        if isinstance(record.exc_info, tuple):
            entry["exception"] = self.formatException(record.exc_info)
        extra: dict[str, object] = record.__dict__
        fields = {k: v for k, v in extra.items() if k not in RESERVED and k not in entry}
        return redact_urls(json.dumps(entry | fields, default=str, ensure_ascii=False))


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    for name in QUIET:
        logging.getLogger(name).setLevel(logging.WARNING)
