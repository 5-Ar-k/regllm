"""Offline stand-ins for network access used by the source-adapter tests."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone

from regllm.sources.http import HttpClient, HttpResponse

Handler = Callable[[str, Mapping[str, str]], HttpResponse]


@dataclass
class FakeFetch:
    """Serve canned responses by URL; record every call."""

    routes: dict[str, Handler | HttpResponse | list[HttpResponse]] = field(default_factory=dict)
    calls: list[tuple[str, dict[str, str]]] = field(default_factory=list)

    def __call__(self, url: str, headers: Mapping[str, str]) -> HttpResponse:
        self.calls.append((url, dict(headers)))
        for prefix, route in self.routes.items():
            if url.startswith(prefix):
                if callable(route):
                    return route(url, headers)
                if isinstance(route, list):
                    return route.pop(0)
                return route
        return HttpResponse(404, b"not found", {}, url)


class FakeTime:
    """Injectable sleep/monotonic pair that records waits instead of sleeping."""

    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds

    def monotonic(self) -> float:
        return self.now


def client(fetch: FakeFetch, timer: FakeTime | None = None, **kwargs) -> HttpClient:
    timer = timer or FakeTime()
    return HttpClient(fetch, sleep=timer.sleep, monotonic=timer.monotonic, **kwargs)


def fixed_clock(*args: int) -> Callable[[], datetime]:
    moment = datetime(*args, tzinfo=timezone.utc)
    return lambda: moment
