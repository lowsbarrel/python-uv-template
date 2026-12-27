# Overview

One Python package built as a hexagon: use cases in a core that knows no library, adapters around it for everything outside, an entry point that joins the two. The rules are in [AGENTS.md](../../AGENTS.md), the reasons in [ADR 0001](../decisions/0001-hexagonal-core.md).

## Who may import whom

```mermaid
flowchart LR
	cli["cli.py"] --> bootstrap["bootstrap.py"]
	bootstrap --> adapters["adapters/"]
	bootstrap --> settings["settings.py"]
	cli --> application["application/"]
	adapters -. implements .-> ports["ports/"]
	application --> ports
	application --> domain["domain/"]
	ports --> domain
	adapters --> shared["shared/"]
	application -- errors only --> shared
```

A layer may import any layer below it, never one above. `lint-imports` checks the direction, the `core` rule of `scripts/check-invariants.py` checks what the three inner layers may import from outside.

## A command, end to end

`app health` crosses every layer:

1. `app/cli.py` parses the arguments, reads `Settings`, sets up logs and traces and opens a span.
2. `container` in `app/bootstrap.py` opens the HTTP client and builds one `HttpProbe` for each of `APP_HEALTH_URLS`. The client is closed when the command ends.
3. `check_health` in `app/application/health.py` runs every probe at once, each with a deadline of two seconds, and raises `AppError(Code.UNAVAILABLE)` when one fails.
4. `HttpProbe` in `app/adapters/http_probe.py` implements the `Probe` port with one request.
5. Back in `app/cli.py` the outcome becomes an exit code. See [errors, logs and traces](observability.md).

With no address configured, `ok` means that the process starts and its settings are valid.
