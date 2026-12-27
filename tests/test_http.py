import httpx2
import pytest
from opentelemetry.trace import StatusCode
lazy from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.adapters.http_probe import HttpProbe
from shared.http import Client


def client(status: int, seen: list[httpx2.Request]) -> Client:
    def answer(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        return httpx2.Response(status)

    return Client(transport=httpx2.MockTransport(answer))


async def test_the_probe_is_traced_without_the_query(spans: InMemorySpanExporter) -> None:
    seen: list[httpx2.Request] = []
    async with client(200, seen) as http:
        probe = HttpProbe(http, "https://rates.example/up?key=hidden")
        await probe.check()
    (span,) = spans.get_finished_spans()
    assert probe.name == "rates.example"
    assert span.name == "GET rates.example"
    assert "hidden" not in span.to_json()
    assert seen[0].headers["traceparent"].split("-")[1] in span.to_json()


async def test_a_failing_service_fails_the_probe_and_the_span(spans: InMemorySpanExporter) -> None:
    async with client(503, []) as http:
        with pytest.raises(httpx2.HTTPStatusError):
            await HttpProbe(http, "https://rates.example").check()
    assert spans.get_finished_spans()[0].status.status_code is StatusCode.ERROR
