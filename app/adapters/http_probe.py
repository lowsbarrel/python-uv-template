from httpx2 import URL

from shared.http import Client


class HttpProbe:
    def __init__(self, client: Client, url: str) -> None:
        self._client = client
        self._url = url
        self.name = URL(url).host

    async def check(self) -> None:
        async with self._client.stream("GET", self._url) as response:
            _ = response.raise_for_status()
