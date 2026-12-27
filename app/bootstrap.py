from collections.abc import AsyncGenerator, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass

from app.adapters.http_probe import HttpProbe
from app.ports.health import Probe
from app.settings import Settings
from shared.http import Client


@dataclass(frozen=True, slots=True)
class Container:
    probes: Sequence[Probe]


@asynccontextmanager
async def container(settings: Settings) -> AsyncGenerator[Container]:
    async with Client() as client:
        yield Container(probes=[HttpProbe(client, str(url)) for url in settings.health_urls])
