import httpx
import pytest

from balenex import BaleAPIError, BaleClient

from dataclasses import dataclass
from enum import Enum
from typing import Any

from balenex.types.base import TelegramObject


@pytest.mark.asyncio
async def test_success_response_and_snake_case():
    seen = {}

    async def handler(request):
        seen["url"] = str(request.url)
        seen["body"] = request.read()
        return httpx.Response(200, json={
        "ok": True,
        "result": {
            "message_id": 7,
            "date": 1700000000,
            "chat": {
                "id": 7,
                "type": "private",
            },
            "text": "سلام",
        }
    })

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("123:abc", http_client=http)
    result = await client.send_message(chat_id=7, text="سلام")
    assert result.message_id == 7
    assert result.text == "سلام"
    assert seen["url"].endswith("/bot123:abc/sendMessage")
    assert b'"text"' in seen["body"]
    await http.aclose()


@pytest.mark.asyncio
async def test_api_error():
    async def handler(request):
        return httpx.Response(200, json={
            "ok": False, "error_code": 400, "description": "Bad Request"
        })

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)
    with pytest.raises(BaleAPIError) as error:
        await client.get_me()
    assert error.value.error_code == 400
    await http.aclose()



@pytest.mark.asyncio
async def test_business_endpoint():
    seen = {}

    async def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "message_id": 1,
                "date": 1700000000,
                "chat": {
                    "id": 1,
                    "type": "private"
                },
                "text": "hi"
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )

    client = BaleClient("token", http_client=http)

    result = await client.call(
        "sendMessage",
        {"chat_id": 1, "text": "hi"},
        business=True
    )

    assert result.message_id == 1
    assert result.text == "hi"
    assert "/business/bot" in seen["url"]

    await http.aclose()


class SerializationStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


@dataclass
class SerializationButton(TelegramObject):
    text: str
    callback_data: str
    optional_value: str | None = None


@dataclass
class SerializationKeyboard(TelegramObject):
    buttons: list[SerializationButton]
    status: SerializationStatus


@pytest.mark.asyncio
async def test_nested_model_serialization_in_request():
    seen = {}

    async def handler(request):
        seen["body"] = request.read()

        return httpx.Response(200, json={
            "ok": True,
            "result": True
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )

    client = BaleClient("token", http_client=http)

    keyboard = SerializationKeyboard(
        buttons=[
            SerializationButton(
                text="شروع",
                callback_data="start"
            ),
            SerializationButton(
                text="راهنما",
                callback_data="help"
            )
        ],
        status=SerializationStatus.ACTIVE
    )

    result = await client.call(
        "testMethod",
        {
            "reply_markup": keyboard
        }
    )

    import json

    body = json.loads(seen["body"])

    assert result is True

    assert body["reply_markup"]["status"] == "active"

    assert body["reply_markup"]["buttons"][0] == {
        "text": "شروع",
        "callback_data": "start"
    }

    assert body["reply_markup"]["buttons"][1] == {
        "text": "راهنما",
        "callback_data": "help"
    }

    assert "optional_value" not in body["reply_markup"]["buttons"][0]

    await http.aclose()