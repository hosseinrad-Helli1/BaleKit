from dataclasses import dataclass
from enum import Enum
from collections.abc import Mapping

import pytest

from balekit.types.base import TelegramObject


class SampleStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


@dataclass
class SampleUser(TelegramObject):
    id: int
    name: str


@dataclass
class SampleData(TelegramObject):
    user: SampleUser | None = None
    users: list[SampleUser] | None = None
    pair: tuple[int, str] | None = None
    settings: dict[str, int] | None = None
    status: SampleStatus | None = None
    value: SampleUser | str | None = None
    user_map: Mapping[str, SampleUser] | None = None


def test_optional_conversion():
    data = SampleData.from_dict({
        "user": {
            "id": 1,
            "name": "Ali",
        }
    })

    assert isinstance(data.user, SampleUser)
    assert data.user.id == 1


def test_union_conversion():
    data = SampleData.from_dict({
        "value": {
            "id": 2,
            "name": "Hossein",
        }
    })

    assert isinstance(data.value, SampleUser)


def test_union_string():
    data = SampleData.from_dict({
        "value": "Hello"
    })

    assert data.value == "Hello"


def test_list_conversion():
    data = SampleData.from_dict({
        "users": [
            {"id": 1, "name": "Ali"},
            {"id": 2, "name": "Reza"},
        ]
    })

    assert len(data.users) == 2
    assert isinstance(data.users[0], SampleUser)


def test_tuple_conversion():
    data = SampleData.from_dict({
        "pair": [10, "Hello"]
    })

    assert data.pair == (10, "Hello")


def test_dict_conversion():
    data = SampleData.from_dict({
        "settings": {
            "volume": 80,
            "brightness": 60,
        }
    })

    assert data.settings["volume"] == 80


def test_mapping_conversion():
    data = SampleData.from_dict({
        "user_map": {
            "first": {
                "id": 1,
                "name": "Ali",
            }
        }
    })

    assert isinstance(data.user_map["first"], SampleUser)


def test_enum_conversion():
    data = SampleData.from_dict({
        "status": "active"
    })

    assert data.status is SampleStatus.ACTIVE


def test_enum_serialization():
    data = SampleData(
        status=SampleStatus.ACTIVE
    )

    result = data.to_dict()

    assert result["status"] == "active"


def test_recursive_serialization():
    data = SampleData(
        user=SampleUser(id=1, name="Ali"),
        users=[
            SampleUser(id=2, name="Reza")
        ],
    )

    result = data.to_dict()

    assert result["user"]["name"] == "Ali"
    assert result["users"][0]["name"] == "Reza"



@pytest.mark.parametrize(
    "payload",
    [
        {"users": "not-a-list"},
        {"users": [{"id": 1, "name": None}]},
        {"settings": {"volume": True}},
        {"pair": [1]},
        {"user": None},
    ],
)
def test_invalid_typed_fields_are_rejected(payload):
    with pytest.raises(TypeError, match="Invalid value"):
        SampleData.from_dict(payload)
