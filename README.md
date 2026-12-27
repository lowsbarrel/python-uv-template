# python-uv-template

A Python base on uv, and nothing about what you build with it: no web framework, no database, no accounts.

The code is hexagonal. `app/domain`, `app/ports` and `app/application` hold the rules and the use cases and know no library, `app/adapters` talks to the outside world, `app/bootstrap.py` wires them together. Dependencies point inward only, and every rule worth keeping is a check that fails, not a sentence to remember.

```sh
mise install && uv sync && lefthook install
uv run app health
sh scripts/verify.sh
```

[AGENTS.md](AGENTS.md) says how the code is organized, [docs](docs/README.md) why. In a fresh copy, start from the `start-project` skill in [.agents/skills](.agents/skills/start-project/SKILL.md). MIT.
