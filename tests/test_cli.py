import asyncio
import json
import os
lazy from pathlib import Path

import pytest

from app import cli
from app.settings import Settings

pytestmark = pytest.mark.usefixtures("environment")


@pytest.fixture
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("APP_HEALTH_URLS", raising=False)
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")


def test_health_answers_ok(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["health"]) == 0
    assert capsys.readouterr().out == "ok\n"


def test_a_refusal_is_one_line_and_exit_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("APP_HEALTH_URLS", '["http://127.0.0.1:1/up"]')
    assert cli.main(["health"]) == 1
    assert capsys.readouterr().err.endswith("\nunavailable: not answering: 127.0.0.1\n")


def test_a_bug_is_logged_with_a_trace(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    async def broken(_settings: Settings) -> None:
        await asyncio.sleep(0)
        raise RuntimeError

    monkeypatch.setattr(cli, "_health", broken)
    assert cli.main(["health"]) == os.EX_SOFTWARE
    entry: dict[str, object] = json.loads(capsys.readouterr().err.splitlines()[-1])
    assert entry["event"] == "unhandled_error"
    assert "trace_id" in entry
