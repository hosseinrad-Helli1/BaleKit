from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from enum import Enum
from types import UnionType
from typing import Any, ClassVar, TypeVar, Union, get_args, get_origin, get_type_hints


T = TypeVar("T", bound="TelegramObject")


def _get_model_type_hints(cls: type) -> dict[str, Any]:
    """Resolve model annotations without losing all fields on one bad hint."""

    try:
        return get_type_hints(cls)
    except (NameError, TypeError):
        # Resolve each field independently. On some supported Python versions,
        # one unresolved forward reference can make get_type_hints() fail for
        # the entire class, leaving every annotation as a plain string.
        module = sys.modules.get(cls.__module__)
        globalns = vars(module) if module is not None else {}
        localns = dict(vars(cls))
        localns[cls.__name__] = cls

        hints: dict[str, Any] = {}
        for field in fields(cls):
            annotation = field.type

            if isinstance(annotation, str):
                try:
                    annotation = eval(annotation, globalns, localns)
                except (NameError, TypeError, SyntaxError):
                    annotation = Any

            hints[field.name] = annotation

        return hints


def _convert_value(value: Any, target_type: Any) -> Any:
    """Convert nested dictionaries and collections into Python models."""

    if value is None or target_type is Any:
        return value

    origin = get_origin(target_type)
    args = get_args(target_type)

    # Optional[T] and T | None, as well as other Union types
    if origin in (Union, UnionType):
        for option in args:
            if option is type(None):
                continue

            try:
                converted = _convert_value(value, option)

                if isinstance(option, type) and isinstance(converted, option):
                    return converted

                if get_origin(option) is not None:
                    return converted

                if option is Any:
                    return converted

            except (TypeError, ValueError):
                continue

        return value

    # Lists
    if origin is list:
        item_type = args[0] if args else Any

        if isinstance(value, list):
            return [_convert_value(item, item_type) for item in value]

        return value

    # Tuples
    if origin is tuple:
        if not isinstance(value, (list, tuple)):
            return value

        if len(args) == 2 and args[1] is Ellipsis:
            return tuple(_convert_value(item, args[0]) for item in value)

        if args:
            return tuple(
                _convert_value(item, args[index])
                if index < len(args) else item
                for index, item in enumerate(value)
            )

        return tuple(value)

    # Dictionaries and mappings
    if origin is dict or (
        isinstance(origin, type) and issubclass(origin, Mapping)
    ):
        key_type, value_type = args if len(args) == 2 else (Any, Any)

        if isinstance(value, Mapping):
            return {
                _convert_value(key, key_type):
                _convert_value(item, value_type)
                for key, item in value.items()
            }

        return value

    # Nested BaleKit models and enums
    if isinstance(target_type, type):
        if issubclass(target_type, TelegramObject):
            if isinstance(value, Mapping):
                return target_type.from_dict(dict(value))

        if issubclass(target_type, Enum):
            return target_type(value)

    return value


def _serialize_value(value: Any) -> Any:
    """Convert Python models and nested collections into JSON-compatible data."""

    if isinstance(value, TelegramObject):
        return value.to_dict()

    if isinstance(value, Enum):
        return value.value

    if isinstance(value, Mapping):
        return {
            key: _serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [_serialize_value(item) for item in value]

    return value


class TelegramObject:
    """
    Base class for BaleKit API objects.

    Features:
        - Dictionary to dataclass conversion
        - API field aliases
        - Nested model conversion
        - Unknown field preservation
        - Recursive serialization
    """

    __api_field_map__: ClassVar[dict[str, str]] = {}

    @property
    def extra_data(self) -> dict[str, Any]:
        return getattr(self, "_extra_data", {})

    @extra_data.setter
    def extra_data(self, value: dict[str, Any]) -> None:
        self._extra_data = value

    @classmethod
    def from_dict(cls: type[T], data: dict[str, Any] | None) -> T | None:
        if data is None:
            return None

        if not isinstance(data, Mapping):
            raise TypeError("data must be a dictionary or mapping.")

        if not is_dataclass(cls):
            raise TypeError(f"{cls.__name__} must be a dataclass.")

        allowed_fields = {
            field.name: field
            for field in fields(cls)
            if field.init
        }
        hints = _get_model_type_hints(cls)

        # Convert API field names to Python field names
        api_to_python = {
            api_name: python_name
            for python_name, api_name in cls.__api_field_map__.items()
        }

        values = {}
        extra_data = {}

        for key, value in data.items():
            python_name = api_to_python.get(key, key)

            if python_name in allowed_fields:
                target_type = hints.get(python_name, Any)
                values[python_name] = _convert_value(value, target_type)
            else:
                extra_data[key] = value

        obj = cls(**values)
        obj.extra_data = extra_data

        return obj

    def to_dict(self) -> dict[str, Any]:
        if not is_dataclass(self):
            raise TypeError(
                "TelegramObject subclasses must be dataclasses."
            )

        result = {}

        for field in fields(self):
            value = getattr(self, field.name)

            if value is not None:
                api_name = self.__api_field_map__.get(
                    field.name,
                    field.name
                )
                result[api_name] = _serialize_value(value)

        for key, value in self.extra_data.items():
            if key not in result:
                result[key] = _serialize_value(value)

        return result
