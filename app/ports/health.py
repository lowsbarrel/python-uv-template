from typing import Protocol


class Probe(Protocol):
    @property
    def name(self) -> str: ...

    async def check(self) -> None: ...
