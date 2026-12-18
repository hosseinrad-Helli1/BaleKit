import pytest

from balenex import BaleResponseError
from balenex.client import BaleClient
from balenex.types import Message, User


def test_new_profile_setters_convert_boolean_results():
    methods = [
        "setMySettings",
        "setMyName",
        "setMyDescription",
        "setMyProfilePhoto",
        "removeMyProfilePhoto",
    ]

    for method in methods:
        assert BaleClient._convert_result(method, True) is True
        assert BaleClient._convert_result(method, False) is False
        with pytest.raises(BaleResponseError):
            BaleClient._convert_result(method, {"ok": True})


def test_send_sticker_converts_message_result():
    result = BaleClient._convert_result(
        "sendSticker",
        {
            "message_id": 17,
            "date": 1700000000,
            "chat": {"id": 123, "type": "private"},
        },
    )

    assert isinstance(result, Message)
    assert result.message_id == 17


def test_get_me_user_includes_can_join_groups():
    user = User.from_dict(
        {
            "id": 123,
            "is_bot": True,
            "first_name": "Test bot",
            "can_join_groups": True,
        }
    )

    assert user.can_join_groups is True
    assert user.to_dict()["can_join_groups"] is True


def test_get_my_name_and_description_keep_raw_result():
    name = {"name": "Example"}
    description = {"description": "Example description"}

    assert BaleClient._convert_result("getMyName", name) == name
    assert BaleClient._convert_result("getMyDescription", description) == description
