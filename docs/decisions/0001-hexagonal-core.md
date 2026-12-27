# 0001 Hexagonal core

Status: accepted

## Context

The easy place for a rule is the command or the handler that needs it. The rule then depends on an SDK, an environment variable and the clock. It cannot be tested without them, and a second entry point copies it.

## Decision

- **Rules and use cases live in `domain`, `ports` and `application`**, one module per feature in each. A use case is an async function over ports.
- **Core knows nothing outside itself.** It imports its own package, `shared.errors` and stdlib modules without I/O. The `core` rule lists what is allowed, so a new dependency is refused until someone decides otherwise. `import-linter` has only lists of what is forbidden, which every new dependency would have to join.
- **Adapters implement ports**, one module per outside service.
- **`bootstrap.py` composes.** It is the only place that knows which adapter serves which port.
- **Parsing happens at the edge.** Adapters and settings use pydantic, core receives typed dataclasses. The type checker carries the guarantee from there.

## Consequences

- A use case is tested with in-memory fakes, in milliseconds.
- One feature touches more files than a script with everything in it.
- We refused a dependency injection library: one function that builds a dataclass does the same job and the type checker reads it.
- We refused feature-first folders (`app/health/domain.py`): layer contracts read directly on layer packages, and a new layer violation is visible in the path.
