import pytest
lazy from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from shared.tracing import configure_tracing, span


def test_a_failed_span_keeps_the_type_and_not_the_message(spans: InMemorySpanExporter) -> None:
    message = "hidden"
    with pytest.raises(ValueError, match="hidden"), span("work"):
        raise ValueError(message)
    (failed,) = spans.get_finished_spans()
    assert failed.status.description == "ValueError"
    assert "hidden" not in failed.to_json()


@pytest.mark.parametrize("endpoint", [None, "http://localhost:4318/"])
def test_spans_have_ids_and_are_recorded_only_for_a_collector(endpoint: str | None) -> None:
    provider = configure_tracing("test", endpoint)
    started = provider.get_tracer("test").start_span("work")
    assert started.get_span_context().is_valid
    assert started.is_recording() is (endpoint is not None)
    provider.shutdown()
