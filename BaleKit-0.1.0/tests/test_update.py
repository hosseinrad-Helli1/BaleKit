import pytest


from balekit.types import (
    Update,
    Message,
    CallbackQuery,
    PreCheckoutQuery,
)


def test_update_message_conversion():
    data = {
        "update_id": 100,
        "message": {
            "message_id": 10,
            "date": 1700000000,
            "chat": {
                "id": 123,
                "type": "private"
            },
            "text": "Hello"
        }
    }

    update = Update.from_dict(data)

    assert isinstance(update, Update)
    assert isinstance(update.message, Message)
    assert update.message.text == "Hello"


def test_update_callback_conversion():
    data = {
        "update_id": 101,
        "callback_query": {
            "id": "callback_123",
            "from": {
                "id": 456,
                "is_bot": False,
                "first_name": "Ali"
            },
            "data": "button_1"
        }
    }

    update = Update.from_dict(data)

    assert isinstance(update.callback_query, CallbackQuery)
    assert update.callback_query.from_user.id == 456
    assert update.callback_query.data == "button_1"


def test_update_pre_checkout_conversion():
    data = {
        "update_id": 102,
        "pre_checkout_query": {
            "id": "payment_123",
            "from": {
                "id": 456,
                "is_bot": False,
                "first_name": "Ali"
            },
            "currency": "IRR",
            "total_amount": 50000,
            "invoice_payload": "order_1"
        }
    }

    update = Update.from_dict(data)

    assert isinstance(update.pre_checkout_query, PreCheckoutQuery)
    assert update.pre_checkout_query.from_user.id == 456
    assert update.pre_checkout_query.total_amount == 50000


def test_update_serialization():
    data = {
        "update_id": 101,
        "callback_query": {
            "id": "callback_123",
            "from": {
                "id": 456,
                "is_bot": False,
                "first_name": "Ali"
            },
            "data": "button_1"
        }
    }

    update = Update.from_dict(data)
    result = update.to_dict()

    assert result["callback_query"]["from"]["id"] == 456
    assert "from_user" not in result["callback_query"]


def test_update_rejects_multiple_event_payloads():
    with pytest.raises(ValueError, match="at most one"):
        Update(
            update_id=1,
            message=Message(
                message_id=1,
                date=1700000000,
                chat={"id": 123, "type": "private"},
            ),
            callback_query=CallbackQuery(
                id="callback",
                from_user={"id": 456, "first_name": "Ali"},
            ),
        )
