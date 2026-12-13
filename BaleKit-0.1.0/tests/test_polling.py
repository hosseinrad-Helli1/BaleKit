import asyncio

import httpx
import pytest

from balekit import BaleAPIError, BaleClient, BaleNetworkError, BaleResponseError
from balekit.polling import get_updates, polling
from balekit.types.update import Update


@pytest.mark.asyncio
async def test_get_updates_returns_typed_update_objects():
    async def handler(request):
        return httpx.Response(
            200,
            json={
                "ok": True,
                "result": [
                    {"update_id": 41},
                    {"update_id": 42},
                ],
            },
        )

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    updates = await get_updates(client)

    assert len(updates) == 2
    assert all(isinstance(update, Update) for update in updates)
    assert [update.update_id for update in updates] == [41, 42]

    await http.aclose()


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def call(self, method, params):
        self.calls.append((method, dict(params)))
        response = self.responses.pop(0)

        if isinstance(response, BaseException):
            raise response

        return response


@pytest.mark.asyncio
async def test_polling_advances_offset_for_typed_updates():
    first = Update(update_id=10)
    second = Update(update_id=11)
    third = Update(update_id=12)
    client = FakeClient([[first, second], [third]])

    updates = polling(client, timeout=0)

    assert await anext(updates) is first
    assert await anext(updates) is second
    assert await anext(updates) is third

    assert [params.get("offset") for _, params in client.calls] == [
        None,
        12,
    ]

    await updates.aclose()


@pytest.mark.asyncio
async def test_polling_retries_network_errors(monkeypatch):
    client = FakeClient([
        BaleNetworkError("connection lost"),
        [Update(update_id=7)],
    ])
    sleep_calls = []

    async def fake_sleep(delay):
        sleep_calls.append(delay)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    updates = polling(client, retry_delay=0.25, timeout=0)
    update = await anext(updates)

    assert update.update_id == 7
    assert len(client.calls) == 2
    assert sleep_calls == [0.25]

    await updates.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "error",
    [
        BaleAPIError("Unauthorized", error_code=401),
        BaleResponseError("Invalid response"),
    ],
)
async def test_polling_propagates_api_and_response_errors(error):
    client = FakeClient([error])
    updates = polling(client, timeout=0)

    with pytest.raises(type(error)):
        await anext(updates)


@pytest.mark.asyncio
async def test_polling_propagates_cancellation():
    client = FakeClient([asyncio.CancelledError()])
    updates = polling(client, timeout=0)

    with pytest.raises(asyncio.CancelledError):
        await anext(updates)


@pytest.mark.asyncio
async def test_polling_rejects_negative_retry_delay():
    updates = polling(FakeClient([]), retry_delay=-0.1)

    with pytest.raises(ValueError, match="retry_delay"):
        await anext(updates)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "kwargs",
    [
        {"offset": True},
        {"offset": 1.5},
        {"limit": True},
        {"limit": 1.5},
        {"timeout": True},
        {"timeout": 1.5},
    ],
)
async def test_get_updates_rejects_non_integer_parameters(kwargs):
    with pytest.raises(TypeError):
        await get_updates(FakeClient([]), **kwargs)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "kwargs",
    [
        {"limit": 0},
        {"limit": 101},
        {"timeout": -1},
    ],
)
async def test_get_updates_rejects_out_of_range_parameters(kwargs):
    with pytest.raises(ValueError):
        await get_updates(FakeClient([]), **kwargs)


@pytest.mark.asyncio
async def test_get_updates_rejects_untyped_results():
    client = FakeClient([[{"update_id": 1}]])

    with pytest.raises(BaleResponseError, match="list of Update objects"):
        await get_updates(client)


@pytest.mark.asyncio
@pytest.mark.parametrize("retry_delay", [True, float("nan"), float("inf"), -0.1, 10**1000])
async def test_polling_rejects_invalid_retry_delay(retry_delay):
    updates = polling(FakeClient([]), retry_delay=retry_delay)

    with pytest.raises(ValueError, match="retry_delay"):
        await anext(updates)
