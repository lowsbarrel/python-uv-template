import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass


async def answers() -> None:
    await asyncio.sleep(0)


@dataclass
class FakeProbe:
    name: str
    answer: Callable[[], Awaitable[object]] = answers

    async def check(self) -> None:
        _ = await self.answer()
