from dataclasses import dataclass
lazy from collections.abc import Iterable

PROBE_TIMEOUT = 2.0


@dataclass(frozen=True, slots=True)
class ProbeResult:
    name: str
    up: bool


def failing(results: Iterable[ProbeResult]) -> list[str]:
    return [result.name for result in results if not result.up]
