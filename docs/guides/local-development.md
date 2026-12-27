# Local development

You need [mise](https://mise.jdx.dev), which installs the pinned Python, uv and lefthook.

```sh
mise install
uv sync
lefthook install
cp .env.example .env      # optional: every variable has a default
uv run app health         # ok
```

## Environment

| Variable | What it does |
| --- | --- |
| `APP_HEALTH_URLS` | JSON list of addresses `app health` must reach. Empty checks the process |
| `APP_LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Where to send traces. Empty sends none |

To add one, declare it with a type in `app/settings.py`, add it to `.env.example` without a real value, and pass it on in `app/bootstrap.py`. A secret is a `SecretStr`. A wrong value stops the program at start, without printing the value.

## Checks

`sh scripts/verify.sh` runs them all. CI runs the same script, then `uv audit`, Trivy, Semgrep and the image.

| Command | What it catches |
| --- | --- |
| `sh scripts/check-secrets.sh` | Credentials in files git does not ignore |
| `uv run python scripts/check-invariants.py [rule ...]` | The rules of the repository. Without a name, all of them |
| `uv run ruff check .`, `uv run ruff format .` | Style, common bugs, banned calls |
| `uv run pyrefly check` | Types, with every error kind on |
| `uv run lint-imports` | An import that crosses a layer |
| `uv run vulture` | Dead code |
| `uv run pylint app shared scripts tests` | Copied code, and nothing else |
| `uv run zizmor --offline .github` | Unsafe or unpinned workflows |
| `uv run pytest` | Behaviour. One file: `uv run pytest --no-cov tests/test_health.py` |

`uv run python scripts/catalog.py` rewrites the catalog in `AGENTS.md` after a public name changes. Committing runs ruff, the secret scan and the invariants. Pushing runs the whole script.

## Image

```sh
docker build -t app .
docker run --rm --read-only app
```

It runs `app health` as a user without privileges. Once there is a command that stays up, make it the `CMD` and `app health` the `HEALTHCHECK`. Secrets are given when the container starts, never while it is built.
