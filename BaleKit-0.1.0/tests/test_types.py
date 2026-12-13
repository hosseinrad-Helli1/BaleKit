
from dataclasses import dataclass

from balekit.types.base import TelegramObject


@dataclass
class SampleChat(TelegramObject):
    id: int
    type: str


@dataclass
class SampleMessage(TelegramObject):
    message_id: int
    text: str | None = None
    chat: SampleChat | None = None


def test_nested_model():
    data = {
        "message_id": 10,
        "text": "Hello Bale",
        "chat": {
            "id": 123,
            "type": "private"
        }
    }

    message = SampleMessage.from_dict(data)

    assert message.message_id == 10
    assert isinstance(message.chat, SampleChat)
    assert message.chat.id == 123


def test_unknown_fields():
    data = {
        "message_id": 10,
        "unknown_field": "BaleKit"
    }

    message = SampleMessage.from_dict(data)

    assert message.extra_data["unknown_field"] == "BaleKit"

    result = message.to_dict()

    assert result["unknown_field"] == "BaleKit"


def test_to_dict():
    message = SampleMessage(
        message_id=10,
        text="Hello",
        chat=SampleChat(id=123, type="private")
    )

    result = message.to_dict()

    assert result["chat"]["id"] == 123
    assert result["text"] == "Hello"


import pytest


def test_from_dict_none():
    result = SampleMessage.from_dict(None)

    assert result is None


def test_from_dict_invalid_type():
    with pytest.raises(TypeError):
        SampleMessage.from_dict("invalid")


def test_to_dict_omits_none():
    message = SampleMessage(
        message_id=10,
        text=None,
        chat=None,
    )

    result = message.to_dict()

    assert "text" not in result
    assert "chat" not in result


def test_nested_extra_data():
    message = SampleMessage.from_dict({
        "message_id": 10,
        "chat": {
            "id": 123,
            "type": "private",
            "custom": "value",
        },
    })

    assert message.chat.extra_data["custom"] == "value"

    result = message.to_dict()

    assert result["chat"]["custom"] == "value"
