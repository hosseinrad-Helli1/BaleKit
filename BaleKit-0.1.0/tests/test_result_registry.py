
import httpx
import pytest

from balekit import BaleClient
from balekit.types import (
    User,
    Message,
    MessageId,
    File,
    WebhookInfo,
    ForumTopic,
)


@pytest.mark.asyncio
async def test_get_me_returns_user():
    def handler(request):
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "id": 123,
                "is_bot": True,
                "first_name": "TestBot",
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    client = BaleClient("test-token", http_client=http)

    result = await client.getMe()

    assert isinstance(result, User)
    assert result.id == 123
    assert result.is_bot is True

    await http.aclose()


@pytest.mark.asyncio
async def test_send_message_returns_message():
    def handler(request):
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "message_id": 10,
                "date": 1700000000,
                "chat": {
                    "id": 123,
                    "type": "private",
                },
                "text": "Hello",
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    client = BaleClient("test-token", http_client=http)

    result = await client.send_message(
        chat_id=123,
        text="Hello"
    )

    assert isinstance(result, Message)
    assert result.message_id == 10
    assert result.text == "Hello"

    await http.aclose()


@pytest.mark.asyncio
async def test_copy_message_returns_message_id():
    def handler(request):
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "message_id": 55
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    client = BaleClient("test-token", http_client=http)

    result = await client.copy_message(
        chat_id=123,
        from_chat_id=456,
        message_id=10
    )

    assert isinstance(result, MessageId)
    assert result.message_id == 55

    await http.aclose()


@pytest.mark.asyncio
async def test_get_file_returns_file():
    def handler(request):
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "file_id": "abc",
                "file_unique_id": "xyz",
                "file_size": 1000,
                "file_path": "files/test.pdf",
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    client = BaleClient("test-token", http_client=http)

    result = await client.get_file(file_id="abc")

    assert isinstance(result, File)
    assert result.file_id == "abc"
    assert result.file_path == "files/test.pdf"

    await http.aclose()


@pytest.mark.asyncio
async def test_get_webhook_info_returns_model():
    def handler(request):
        return httpx.Response(200, json={
            "ok": True,
            "result": {
                "url": "https://example.com/webhook"
            }
        })

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    client = BaleClient("test-token", http_client=http)

    result = await client.get_webhook_info()

    assert isinstance(result, WebhookInfo)
    assert result.url == "https://example.com/webhook"

    await http.aclose()

from balekit.exceptions import BaleResponseError


@pytest.mark.parametrize(
    "method,result,expected",
    [
        ("setWebhook", True, True),
        ("deleteWebhook", True, True),
        ("sendChatAction", True, True),
        ("answerCallbackQuery", True, True),
        ("getChatMembersCount", 150, 150),
        ("createInvoiceLink", "https://example.com/invoice",
         "https://example.com/invoice"),
    ]
)
def test_primitive_result_types(method, result, expected):
    converted = BaleClient._convert_result(method, result)

    assert converted == expected
    assert type(converted) is type(expected)


@pytest.mark.parametrize(
    "method",
    [
        "setWebhook",
        "SETWEBHOOK",
        "setwebhook",
        "SetWebhook",
        "SeTwEbHoOk",
    ]
)
def test_result_registry_is_case_insensitive(method):
    result = BaleClient._convert_result(method, True)

    assert result is True


@pytest.mark.parametrize(
    "method,result",
    [
        ("setWebhook", "true"),
        ("deleteWebhook", 1),
        ("getChatMembersCount", True),
        ("createInvoiceLink", 123),
    ]
)
def test_invalid_primitive_result_type(method, result):
    with pytest.raises(BaleResponseError):
        BaleClient._convert_result(method, result)


@pytest.mark.parametrize(
    "result",
    [
        {"message_id": 10, "date": 1700000000, "chat": None},
        {
            "message_id": True,
            "date": 1700000000,
            "chat": {"id": 123, "type": "private"},
        },
    ],
)
def test_message_result_rejects_invalid_nested_field_types(result):
    with pytest.raises(BaleResponseError):
        BaleClient._convert_result("sendMessage", result)



def test_create_forum_topic_returns_typed_model():
    result = BaleClient._convert_result(
        "createForumTopic",
        {"message_thread_id": 321, "name": "پشتیبانی"},
    )

    assert isinstance(result, ForumTopic)
    assert result.message_thread_id == 321
