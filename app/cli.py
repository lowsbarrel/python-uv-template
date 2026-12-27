import argparse
import asyncio
import logging
import os
import sys
lazy from collections.abc import Sequence

from app.application.health import check_health
from app.bootstrap import container
from app.settings import Settings
from shared.errors import AppError
from shared.logs import configure_logging
from shared.tracing import configure_tracing, span

log = logging.getLogger(__name__)


class Arguments(argparse.Namespace):
    command: str


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="app")
    commands = parser.add_subparsers(dest="command", required=True)
    _ = commands.add_parser("health", help="exit 0 when everything the app needs answers")
    return parser


async def _health(settings: Settings) -> None:
    async with container(settings) as built:
        await check_health(built.probes)
    _ = sys.stdout.write("ok\n")


def _run(command: str, settings: Settings) -> int:
    with span(command):
        try:
            asyncio.run(_health(settings))
        except AppError as error:
            _ = sys.stderr.write(f"{error.code}: {error}\n")
            return 1
        except Exception:
            log.exception("unhandled_error")
            return os.EX_SOFTWARE
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv, Arguments())
    settings = Settings()
    configure_logging(settings.log_level)
    endpoint = str(settings.otlp_endpoint) if settings.otlp_endpoint is not None else None
    tracing = configure_tracing("app", endpoint)
    try:
        return _run(args.command, settings)
    finally:
        tracing.shutdown()
