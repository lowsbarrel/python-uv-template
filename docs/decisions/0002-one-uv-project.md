# 0002 One uv project, pinned

Status: accepted

## Context

A Python repository can need a version manager, an installer, a lock tool, a build tool and a task runner. A workspace adds a `pyproject.toml` per package. The versions then differ between a laptop, CI and production.

## Decision

- **uv does everything about the environment**: resolution, lock, install, run, audit. There is no pip, poetry or requirements file.
- **One project** with top-level packages: `app/` and `shared/`. A second app is another package. The boundary is an `import-linter` contract, not a second `pyproject.toml`.
- **Versions are pinned** in `mise.toml` for machines and CI, by digest in `Dockerfile` for production. They change together.
- **uv is set to refuse**: `no-build` installs wheels only, so no dependency runs code at install. `exclude-newer` keeps out releases younger than a week. CI and hooks pass `--locked`. The index strategy stays the default, `first-index`, which stops dependency confusion.

## Consequences

- One install, one lockfile, one set of versions to know.
- A dependency that ships only a source distribution is refused. Decide in the open: `no-build-package` and a line here.
- A fix published today waits a week, unless `exclude-newer-package` names it.
- When two apps need conflicting versions of a dependency, move to a uv workspace.
