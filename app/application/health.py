import asyncio
import logging
lazy from collections.abc import Sequence

from app.domain.health import PROBE_TIMEOUT, ProbeResult, failing
from app.ports.health import Probe
from shared.errors import AppError, Code

log = logging.getLogger(__name__)


async def _run(probe: Probe, seconds: float) -> ProbeResult:
    try:
        async with asyncio.timeout(seconds):
            await probe.check()
    except Exception:
        log.exception("health_probe_failed", extra={"probe": probe.name})
        return ProbeResult(probe.name, up=False)
    return ProbeResult(probe.name, up=True)


async def check_health(probes: Sequence[Probe], seconds: float = PROBE_TIMEOUT) -> None:
    down = failing(await asyncio.gather(*(_run(probe, seconds) for probe in probes)))
    if len(down) > 0:
        raise AppError(Code.UNAVAILABLE, f"not answering: {', '.join(down)}")
