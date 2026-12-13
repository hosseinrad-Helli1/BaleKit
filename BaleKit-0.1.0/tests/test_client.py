import httpx
import pytest

from balekit import BaleAPIError, BaleClient, BaleNetworkError, BaleResponseError

from dataclasses import dataclass
from enum import Enum
from typing import Any

from balekit.types.base import TelegramObject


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
                "message_id": 8,
                "date": 1700000000,
                "chat": {"id": 1, "type": "private"},
                "text": "hi",
            },
        })

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)
    message = await client.call("sendMessage", {"chat_id": 1, "text": "hi"}, business=True)
    assert message.message_id == 8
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

@pytest.mark.asyncio
async def test_get_file_bytes_success():
    async def handler(request):
        assert request.url.path.endswith("/file/bottoken/documents/file.pdf")
        return httpx.Response(200, content=b"file contents")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    assert await client.get_file_bytes("documents/file.pdf") == b"file contents"

    await http.aclose()


@pytest.mark.asyncio
async def test_get_file_bytes_http_error_is_response_error():
    async def handler(request):
        return httpx.Response(404, text="Not found")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(BaleResponseError, match="HTTP 404"):
        await client.get_file_bytes("missing.pdf")

    await http.aclose()


@pytest.mark.asyncio
async def test_get_file_bytes_transport_error_is_network_error():
    async def handler(request):
        raise httpx.ConnectError("offline", request=request)

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(BaleNetworkError, match="offline"):
        await client.get_file_bytes("documents/file.pdf")

    await http.aclose()



@pytest.mark.asyncio
async def test_get_query_serializes_nested_values_and_omits_none():
    import json

    seen = {}

    async def handler(request):
        seen["params"] = request.url.params
        return httpx.Response(200, json={"ok": True, "result": True})

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    result = await client.call(
        "testMethod",
        {
            "reply_markup": {"inline_keyboard": [[{"text": "بزن", "callback_data": "x"}]]},
            "disable_notification": False,
            "optional": None,
        },
        http_method="GET",
    )

    assert result is True
    assert json.loads(seen["params"]["reply_markup"])["inline_keyboard"][0][0]["callback_data"] == "x"
    assert seen["params"]["disable_notification"] == "false"
    assert "optional" not in seen["params"]
    await http.aclose()


@pytest.mark.asyncio
async def test_delete_message_returns_boolean():
    async def handler(request):
        return httpx.Response(200, json={"ok": True, "result": True})

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    assert await client.delete_message(chat_id=1, message_id=2) is True
    await http.aclose()


@pytest.mark.asyncio
async def test_business_api_rejects_multipart_upload():
    from balekit import InputFile

    async def handler(request):
        raise AssertionError("The request must be rejected before transport.")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(ValueError, match="does not support multipart"):
        await client.send_photo(
            chat_id=1,
            photo=InputFile(b"image-bytes"),
            business=True,
        )

    await http.aclose()


@pytest.mark.asyncio
async def test_business_api_rejects_media_url():
    async def handler(request):
        raise AssertionError("The request must be rejected before transport.")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(ValueError, match="file_id only"):
        await client.send_photo(
            chat_id=1,
            photo="https://example.com/image.jpg",
            business=True,
        )

    await http.aclose()


@pytest.mark.asyncio
async def test_business_api_rejects_unsupported_method():
    async def handler(request):
        raise AssertionError("The request must be rejected before transport.")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(ValueError, match="not documented"):
        await client.get_chat(chat_id=1, business=True)

    await http.aclose()


@pytest.mark.asyncio
async def test_multipart_upload_keeps_caller_stream_open():
    from io import BytesIO
    from balekit import InputFile

    stream = BytesIO(b"upload payload")
    seen = {}

    async def handler(request):
        seen["content_type"] = request.headers["content-type"]
        seen["body"] = await request.aread()
        return httpx.Response(200, json={"ok": True, "result": True})

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    assert await client.call(
        "testUpload",
        {"document": InputFile(stream, filename="payload.bin", content_type="application/octet-stream")},
    ) is True

    assert "multipart/form-data" in seen["content_type"]
    assert b"payload.bin" in seen["body"]
    assert b"upload payload" in seen["body"]
    assert not stream.closed

    stream.close()
    await http.aclose()



@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        {"ok": False, "error_code": "400", "description": "Bad Request"},
        {"ok": False, "error_code": True, "description": "Bad Request"},
        {"ok": False, "error_code": 400, "description": []},
        {"ok": False, "error_code": 400, "parameters": []},
        {"ok": True},
    ],
)
async def test_malformed_response_envelopes_raise_response_error(payload):
    async def handler(request):
        return httpx.Response(200, json=payload)

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(BaleResponseError):
        await client.call("unknownMethod")

    await http.aclose()



@pytest.mark.asyncio
async def test_business_api_rejects_attach_reference():
    async def handler(request):
        raise AssertionError("The request must be rejected before transport.")

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = BaleClient("token", http_client=http)

    with pytest.raises(ValueError, match="file_id only"):
        await client.send_photo(
            chat_id=1,
            photo="attach://some_file",
            business=True,
        )

    await http.aclose()
