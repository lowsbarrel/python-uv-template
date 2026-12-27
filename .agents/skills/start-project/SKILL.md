---
name: start-project
description: Turn a fresh copy of this template into a named project. Renames the package, the command and the settings prefix, rewrites the README, and settles the first decisions with the owner. Use for "start a project", "set up the project", "rename the template" or the first session in a fresh copy.
---

# Start a project

Do it once, on a fresh copy, before the first feature. Run everything from the repo root.

## 1. Look

If `git status --short` is not empty, ask before you start. Then see it green once, so that a later failure is yours: `mise install`, `uv sync`, `lefthook install`, `sh scripts/verify.sh`.

## 2. Ask

In one message, with your proposal for each:

- The name of the project in kebab-case and one sentence that says what it does.
- The name of the package and of the command, instead of `app`.
- The licence and who holds the copyright. The template is MIT; a private product usually is not.
- Who owns the code (`.github/CODEOWNERS`).

## 3. Rename

- `git mv app <package>`, then replace `app` as a package name in imports, `pyproject.toml` (scripts, wheel packages, coverage, ruff, pyrefly, vulture, import-linter), `scripts/verify.sh`, `Dockerfile`, `.dockerignore`, `.github/workflows/ci.yml`, `.vscode/launch.json`, `AGENTS.md` and `docs/`. In `tests/test_checks.py` it is the name of a sample repository: leave it.
- The command and the service name of the traces are in `<package>/cli.py`. The prefix `APP_` is in `<package>/settings.py`, `.env.example`, `tests/test_cli.py` and the docs.
- Find the rest with `git grep -nwE 'app|APP_[A-Z_]+|python-uv-template'`. `AppError` keeps its name.
- Rewrite `README.md` for the project. Do not edit the template's text into shape.

Then `uv lock`, `uv sync`, `uv run python scripts/catalog.py`, `uv run ruff check --fix .`, `uv run ruff format .` and `sh scripts/verify.sh`.

## 4. Decide

Settle with the owner what the first feature needs: an entry point (command, API, bot, worker), a database, where it runs. Give two or three real options, what each costs, and the one you would take. "Not yet" is an answer. Each decision is a record in `docs/decisions/` with a line in `docs/README.md`. Record only: building them is a task of its own.

## 5. Finish

When `sh scripts/verify.sh` is green and the owner agrees, delete `.agents/skills/start-project/` and its link in `README.md`. Report the names, the decisions and what was left for later. Commit only if the owner asks. Creating the remote repository and running `.github/repo-setup.sh` is the owner's.
