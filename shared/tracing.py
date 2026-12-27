from contextlib import contextmanager
lazy from collections.abc import Generator

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ALWAYS_OFF, ALWAYS_ON
from opentelemetry.trace import Span, SpanKind, StatusCode


def configure_tracing(service: str, endpoint: str | None) -> TracerProvider:
    # Unsampled spans still carry ids, so log lines correlate without a collector.
    provider = TracerProvider(
        resource=Resource.create({SERVICE_NAME: service}),
        sampler=ALWAYS_OFF if endpoint is None else ALWAYS_ON,
    )
    if endpoint is not None:
        exporter = OTLPSpanExporter(endpoint=f"{endpoint.rstrip('/')}/v1/traces")
        provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    return provider


@contextmanager
def span(
    name: str, kind: SpanKind = SpanKind.INTERNAL, **attributes: str | float
) -> Generator[Span]:
    # An error message can hold a URL or content, so a failed span keeps only the type.
    with trace.get_tracer("shared").start_as_current_span(
        name,
        kind=kind,
        attributes=attributes,
        record_exception=False,
        set_status_on_exception=False,
    ) as current:
        try:
            yield current
        except Exception as error:
            current.set_status(StatusCode.ERROR, type(error).__name__)
            raise
