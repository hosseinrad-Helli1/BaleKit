import pytest


from balekit.types import (
    User,
    Chat,
    ChatFullInfo,
    Message,
    MessageEntity,
)


def test_user_model():
    user = User.from_dict({
        "id": 123456789012,
        "is_bot": False,
        "first_name": "Hossein",
        "username": "test_user",
    })

    assert user.id == 123456789012
    assert user.first_name == "Hossein"


def test_chat_model():
    chat = Chat.from_dict({
        "id": 123,
        "type": "private",
        "first_name": "Ali",
    })

    assert chat.id == 123
    assert chat.type == "private"


def test_chat_full_info():
    chat = ChatFullInfo.from_dict({
        "id": 123,
        "type": "group",
        "title": "Test Group",
        "description": "A test group",
    })

    assert isinstance(chat, ChatFullInfo)
    assert chat.description == "A test group"


def test_message_model():
    message = Message.from_dict({
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "text": "Hello Bale",
    })

    assert isinstance(message.chat, Chat)
    assert message.text == "Hello Bale"


def test_message_entity():
    entity = MessageEntity.from_dict({
        "type": "bot_command",
        "offset": 0,
        "length": 6,
    })

    assert entity.type == "bot_command"
    assert entity.length == 6


from balekit.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    CallbackQuery,
)



def test_to_dict():
    user = User(
        id=123,
        is_bot=False,
        first_name="Hossein",
    )

    data = user.to_dict()

    assert data == {
        "id": 123,
        "is_bot": False,
        "first_name": "Hossein",
    }


def test_extra_data():
    user = User.from_dict({
        "id": 123,
        "is_bot": False,
        "first_name": "Hossein",
        "custom_field": "test",
    })

    assert user.extra_data["custom_field"] == "test"

    data = user.to_dict()

    assert data["custom_field"] == "test"


def test_nested_list_conversion():
    message = Message.from_dict({
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "entities": [
            {
                "type": "bot_command",
                "offset": 0,
                "length": 6,
            }
        ],
    })

    assert isinstance(message.entities[0], MessageEntity)


def test_none_fields_are_omitted():
    user = User(
        id=123,
        is_bot=False,
        first_name="Hossein",
    )

    data = user.to_dict()

    assert "username" not in data
    assert "last_name" not in data


def test_keyboard_union_conversion():
    markup = InlineKeyboardMarkup.from_dict({
        "inline_keyboard": [
            [
                {
                    "text": "Click",
                    "callback_data": "test",
                }
            ]
        ]
    })

    button = markup.inline_keyboard[0][0]

    assert isinstance(button, InlineKeyboardButton)
    assert button.callback_data == "test"


def test_callback_query_from_alias():
    query = CallbackQuery.from_dict({
        "id": "123",
        "from": {
            "id": 456,
            "is_bot": False,
            "first_name": "Ali",
        },
        "data": "test",
    })

    assert query.from_user.id == 456

    data = query.to_dict()

    assert "from" in data
    assert "from_user" not in data



def test_user_current_bot_capability_fields():
    user = User.from_dict({
        "id": 123,
        "is_bot": True,
        "first_name": "TestBot",
        "has_main_web_app": True,
        "has_topics_enabled": True,
        "allows_users_to_create_topics": False,
    })

    assert user.has_main_web_app is True
    assert user.has_topics_enabled is True
    assert user.allows_users_to_create_topics is False
    assert user.to_dict()["has_topics_enabled"] is True



def test_user_requires_documented_identity_fields():
    with pytest.raises(TypeError):
        User.from_dict({
            "id": 123,
            "first_name": "TestBot",
        })
