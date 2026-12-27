import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parents[1] / "scripts"
PYPROJECT = '[tool.hatch.build.targets.wheel]\npackages = ["app"]\n'
CASES = [
    ("dashes", "README.md", "a - b", "a \u2014 b"),
    ("source-size", "app/cli.py", "x = 1\n" * 400, "x = 1\n" * 401),
    ("comments", "app/cli.py", "# one\nx = 1\n# two\n", "# one\n# two\n"),
    ("comments", "app/cli.py", "x = 1  # noqa: F841\n", "def f():\n    'Does f.'\n"),
    ("comments", "Dockerfile", "RUN echo '# kept'\n", "RUN true # why\n"),
    ("barrels", "app/__init__.py", "", "from app import cli\n"),
    ("pins", "Dockerfile", "FROM a@sha256:0 AS b\nFROM b\n", "FROM python:3\n"),
    ("core", "app/domain/a.py", "import re\nfrom app.domain import b\n", "import httpx2\n"),
    ("core", "app/domain/a.py", "from shared.errors import Code\n", "from shared import http\n"),
    ("core", "app/ports/a.py", "def f(now): ...\n", "x = datetime.now(UTC)\n"),
    ("core", "app/application/a.py", "import asyncio\n", "from os import environ\n"),
    ("log-events", "app/cli.py", "log.info('app_started')\n", "log.info('App started')\n"),
    ("log-events", "app/cli.py", "log.info('a', extra=b)\n", "log.info('a', b)\n"),
]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _ = subprocess.run(["git", "init", "-q", tmp_path], check=True)
    add(tmp_path, "pyproject.toml", PYPROJECT)
    return tmp_path


def run(cwd: Path, *command: str | Path) -> tuple[int, str]:
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    return done.returncode, done.stdout + done.stderr


def add(repo: Path, name: str, code: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(code, encoding="utf-8")


@pytest.mark.parametrize(("rule", "name", "accepted", "refused"), CASES)
def test_a_rule_accepts_one_and_refuses_the_other(
    repo: Path, rule: str, name: str, accepted: str, refused: str
) -> None:
    check = (sys.executable, SCRIPTS / "check-invariants.py", rule)
    add(repo, name, accepted)
    assert run(repo, *check) == (0, "check-invariants: no violations\n")
    add(repo, name, refused)
    code, output = run(repo, *check)
    assert (code, f"[{rule}] {name}" in output) == (1, True)


def test_the_catalog_is_stale_until_it_is_written(repo: Path) -> None:
    check = (sys.executable, SCRIPTS / "check-invariants.py", "catalog")
    add(repo, "app/cli.py", "LIMIT = 1\n_hidden = 2\ndef main(): ...\n")
    add(repo, "AGENTS.md", "# Rules\n\n## Catalog\n\n## After\n\nkept\n")
    assert run(repo, *check)[0] == 1
    assert run(repo, sys.executable, SCRIPTS / "catalog.py")[0] == 0
    assert run(repo, *check)[0] == 0
    agents = (repo / "AGENTS.md").read_text(encoding="utf-8")
    assert "- `app.cli`: LIMIT, main\n\n## After\n\nkept\n" in agents


def test_a_secret_is_found_before_it_is_staged(repo: Path) -> None:
    check = ("sh", SCRIPTS / "check-secrets.sh")
    assert run(repo, *check)[0] == 0
    add(repo, "notes.txt", "AKIA" + "A" * 16)
    code, output = run(repo, *check)
    assert (code, "notes.txt" in output) == (1, True)


def test_the_secret_scan_never_passes_when_it_cannot_run(tmp_path: Path) -> None:
    assert run(tmp_path, "sh", SCRIPTS / "check-secrets.sh")[0] != 0
