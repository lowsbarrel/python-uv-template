# Errors, logs and traces

## Errors

A use case refuses by raising `AppError` with a code from `shared/errors.py`.

```python
raise AppError(Code.NOT_FOUND, "no invoice with this id")
```

| Code | When |
| --- | --- |
| `invalid` | The input was refused |
| `not_found` | It does not exist |
| `conflict` | It changed meanwhile, or the state does not allow it |
| `unavailable` | Something we depend on does not answer. Trying again may work |

Add a code when an entry point has to answer differently, not for every reason. Raise from the caught error (`raise ... from error`), so the log keeps the chain.

`app/cli.py` decides what the caller sees:

| Outcome | Exit code | Output |
| --- | --- | --- |
| Success | 0 | The result on standard output |
| `AppError` | 1 | `code: message` on standard error |
| Wrong arguments | 2 | Usage, from `argparse` |
| Anything else | 70 | One `unhandled_error` line in the log, with the exception |

Another entry point, such as an HTTP API, does the same with statuses, and does not show the message to strangers.

## Logs

Standard `logging`, one JSON object per line on standard error:

```python
log.warning("rates_refresh_failed", extra={"provider_id": provider_id, "attempt": attempt})
```

```json
{"time": "...", "level": "warning", "logger": "app.application.rates", "event": "rates_refresh_failed", "trace_id": "...", "span_id": "...", "provider_id": 7, "attempt": 2}
```

- The event is a snake_case literal, so each one can be found with a search.
- `time`, `level`, `logger`, `event`, `trace_id`, `span_id` and `exception` belong to the logger, which wins over a field with the same name. The attributes of a `LogRecord`, such as `name` or `args`, cannot be fields: `logging` refuses some and the formatter drops the rest.
- Log a failure once, where it is handled, with `log.exception`.
- The user, password, query and hash of every URL are removed from the whole line. It is a net, not a permission: a secret in a field of your own, or in the path of a URL, still gets through.

## Traces

OpenTelemetry. Set `OTEL_EXPORTER_OTLP_ENDPOINT` to the base address of a collector that speaks OTLP over HTTP and spans are sent there. Without it nothing is recorded or sent, and the log lines of a command still share a trace id.

- `app/cli.py` opens one span per command, `shared/http.py` one per request, without the path or the query. The trace is passed on in `traceparent`.
- Add one where the time of a step matters: `with span("files put", file_id=file_id):`.
- A failed span keeps the type of the error, never its message.
