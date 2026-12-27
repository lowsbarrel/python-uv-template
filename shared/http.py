from http import HTTPStatus
from typing import Any, override

import httpx2
from opentelemetry.propagate import inject
from opentelemetry.trace import SpanKind, StatusCode

from shared.tracing import span


class Client(httpx2.AsyncClient):
    @override
    async def send(self, request: httpx2.Request, **options: Any) -> httpx2.Response:  # pyrefly: ignore[explicit-any]
        with span(f"{request.method} {request.url.host}", SpanKind.CLIENT) as current:
            current.set_attribute("http.request.method", request.method)
            current.set_attribute("server.address", request.url.host)
            inject(request.headers)
            response = await super().send(request, **options)
            current.set_attribute("http.response.status_code", response.status_code)
            if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
                current.set_status(StatusCode.ERROR)
            return response
