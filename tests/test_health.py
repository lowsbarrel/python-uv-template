import asyncio

import pytest

from app.application.health import check_health
from shared.errors import AppError, Code
from tests.fakes import FakeProbe


async def refuses() -> None:
    await asyncio.sleep(0)
    raise ConnectionError


async def test_names_only_the_probes_that_fail() -> None:
    with pytest.raises(AppError, match=r"^not answering: rates$") as caught:
        await check_health([FakeProbe("rates", refuses), FakeProbe("mail")])
    assert caught.value.code is Code.UNAVAILABLE


async def test_a_probe_that_hangs_is_down() -> None:
    hangs = FakeProbe("rates", asyncio.Event().wait)
    with pytest.raises(AppError, match="rates"):
        await check_health([hangs], seconds=0.01)
