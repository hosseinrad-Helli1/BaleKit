
from balekit.types import Message, User, Chat


def test_from_field_mapping():
    data = {
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private"
        },
        "from": {
            "id": 456,
            "is_bot": False,
            "first_name": "Ali"
        },
        "text": "Hello"
    }

    message = Message.from_dict(data)

    assert isinstance(message, Message)
    assert isinstance(message.from_user, User)
    assert message.from_user.id == 456
    assert message.from_user.first_name == "Ali"


def test_from_field_serialization():
    message = Message(
        message_id=10,
        date=1700000000,
        chat=Chat(id=123, type="private"),
        from_user=User(id=456, is_bot=False, first_name="Ali")
    )

    result = message.to_dict()

    assert "from" in result
    assert "from_user" not in result
    assert result["from"]["id"] == 456


def test_optional_nested_model():
    data = {
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private"
        },
        "from": None
    }

    message = Message.from_dict(data)

    assert message.from_user is None


def test_nested_list_conversion():
    data = {
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private"
        },
        "entities": [
            {
                "type": "bold",
                "offset": 0,
                "length": 5
            }
        ]
    }

    message = Message.from_dict(data)

    assert len(message.entities) == 1
    assert message.entities[0].type == "bold"
