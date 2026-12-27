# Adding a feature

From the inside out. The example reads exchange rates from another service. `health` is the same shape, working: copy it.

## 1. What is true: `app/domain/rates.py`

```python
from dataclasses import dataclass
from datetime import datetime, timedelta

MAX_AGE = timedelta(hours=6)


@dataclass(frozen=True, slots=True)
class Rate:
    currency: str
    value: float
    read_at: datetime


def is_fresh(rate: Rate, now: datetime) -> bool:
    return now - rate.read_at < MAX_AGE
```

No clock, no ids, no chance, no I/O. What changes from one call to the next is an argument.

## 2. What you need: `app/ports/rates.py`

```python
from typing import Protocol

from app.domain.rates import Rate


class Rates(Protocol):
    async def get(self, currency: str) -> Rate | None: ...
```

Use the words of the feature, not those of the service behind it. A list takes a limit.

## 3. What it does: `app/application/rates.py`

```python
async def get_rate(rates: Rates, currency: str, now: datetime) -> Rate:
    try:
        async with asyncio.timeout(DEADLINE):
            rate = await rates.get(currency)
    except TimeoutError as error:
        raise AppError(Code.UNAVAILABLE, "the rates service did not answer") from error
    if rate is None:
        raise AppError(Code.NOT_FOUND, "no rate for this currency")
    if not is_fresh(rate, now):
        raise AppError(Code.UNAVAILABLE, "the rate is too old")
    return rate
```

Write its test in `tests/test_rates.py` with a fake in `tests/fakes.py`: the right answer, then each refusal.

## 4. Who answers: `app/adapters/rates_api.py`

A class that implements the port with `shared.http.Client`. Parse the answer with a pydantic model and return the domain type. A service that does not answer is `AppError(Code.UNAVAILABLE, ...)`, raised from the caught error. Test it with `httpx2.MockTransport` and a real payload, quirks included. An SDK is imported here and nowhere else.

## 5. Join them

Add a field to `Container` in `app/bootstrap.py`, the address to `app/settings.py` and `.env.example`, and the command to `app/cli.py`. The command reads its arguments, passes `datetime.now(UTC)`, calls one use case and writes the result. It holds no rule.

If the app is useless without that service, add its address to `APP_HEALTH_URLS`.

## 6. Finish

```sh
uv run python scripts/catalog.py
uv run ruff format .
sh scripts/verify.sh
```
