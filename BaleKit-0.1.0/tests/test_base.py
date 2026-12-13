from dataclasses import dataclass
from enum import Enum
from collections.abc import Mapping
import sys
from typing import Union, get_args, get_origin
from types import UnionType

import pytest

from balekit.types.base import TelegramObject, _get_model_type_hints, _convert_value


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


def test_python310_type_hints_diagnostic():
    if sys.version_info[:2] == (3, 10):
        hints = _get_model_type_hints(SampleData)
        annotation = hints["users"]
        option = get_args(annotation)[0]
        direct = _convert_value(
            [{"id": 1, "name": "Ali"}],
            option,
        )
        union_value = _convert_value(
            [{"id": 1, "name": "Ali"}],
            annotation,
        )
        details = {
            "union_origin": repr(get_origin(annotation)),
            "union_matches": get_origin(annotation) in (Union, UnionType),
            "union_args": repr(get_args(annotation)),
            "option": repr(option),
            "option_origin": repr(get_origin(option)),
            "direct_conversion": repr(direct),
            "union_conversion": repr(union_value),
            "model_subclass": issubclass(SampleUser, TelegramObject),
        }
        pytest.fail(repr(details))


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
    data = SampleData.from_dict({"value": "Hello"})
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
    data = SampleData.from_dict({"pair": [10, "Hello"]})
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
    data = SampleData.from_dict({"status": "active"})
    assert data.status is SampleStatus.ACTIVE


def test_enum_serialization():
    data = SampleData(status=SampleStatus.ACTIVE)
    result = data.to_dict()
    assert result["status"] == "active"


def test_recursive_serialization():
    data = SampleData(
        user=SampleUser(id=1, name="Ali"),
        users=[SampleUser(id=2, name="Reza")],
    )
    result = data.to_dict()
    assert result["user"]["name"] == "Ali"
    assert result["users"][0]["name"] == "Reza"
