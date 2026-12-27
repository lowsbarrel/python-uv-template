# 0003 Checks instead of conventions, at the strictest setting

Status: accepted

## Context

A convention in a document holds while the people who wrote it review every change. Then the team grows, or agents write most of the code, and the document describes a repository that no longer exists. Strictness added later never comes, because the backlog of findings is already large.

## Decision

- **A rule worth keeping is a check that fails.** An existing tool comes first, a rule in `scripts/check-invariants.py` when no tool knows it. Each has a test with a case it accepts and one it refuses.
- **Each tool runs at its strictest**, and what is off is listed here:

| Tool | Setting | Off, and why |
| --- | --- | --- |
| ruff | `select = ["ALL"]`, `preview = true` | `D`: there are no docstrings. `COM812`: conflicts with the formatter. `CPY`: the licence is one file |
| pyrefly | `preset = "all"`, warnings fail, `strict-callable-subtyping`, `treat-all-caps-as-final`, no inference from first use | `partially-unknown-type`: every `async def` returns `Coroutine[Any, Any, T]`, so it fires on each awaited call |
| pytest | `strict = true`, warnings are errors, 100% branch coverage | Nothing |
| uv | `no-build`, `exclude-newer`, `--locked` | Nothing |

- **`scripts/` and `tests/` have a few ruff exceptions** in `pyproject.toml`: they print, assert and start processes.
- **`pylint` runs one checker**, `duplicate-code`, because ruff has none. ruff is the linter.
- **`scripts/verify.sh` is the one definition of done.** Hooks and CI call it.

## Consequences

- Reviews are about the problem, not about the layout.
- `preview` rules can change when ruff is updated, so the update is a change of its own.
- Results that are not used are assigned to `_`, and `None` and emptiness are compared explicitly. It is more to write, and it is always clear which case was meant.
- A rule that blocks real work is changed in the configuration and in this table, not suppressed line by line.
