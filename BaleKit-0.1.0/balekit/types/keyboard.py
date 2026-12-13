
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class WebAppInfo(TelegramObject):
    url: str


@dataclass
class CopyTextButton(TelegramObject):
    text: str

    def __post_init__(self) -> None:
        if not isinstance(self.text, str) or not 1 <= len(self.text) <= 256:
            raise ValueError("CopyTextButton.text must contain 1 to 256 characters.")


@dataclass
class KeyboardButton(TelegramObject):
    text: str
    request_contact: bool | None = None
    request_location: bool | None = None
    web_app: WebAppInfo | None = None


@dataclass
class ReplyKeyboardMarkup(TelegramObject):
    keyboard: list[list[KeyboardButton | str]]


@dataclass
class InlineKeyboardButton(TelegramObject):
    text: str
    url: str | None = None
    callback_data: str | None = None
    web_app: WebAppInfo | None = None
    copy_text: CopyTextButton | None = None

    def __post_init__(self) -> None:
        optional_values = (
            self.url,
            self.callback_data,
            self.web_app,
            self.copy_text,
        )
        if sum(value is not None for value in optional_values) > 1:
            raise ValueError(
                "An InlineKeyboardButton can have only one optional action field."
            )

        if self.callback_data is not None:
            if not isinstance(self.callback_data, str):
                raise TypeError("callback_data must be a string.")
            size = len(self.callback_data.encode("utf-8"))
            if not 1 <= size <= 64:
                raise ValueError(
                    "callback_data must contain between 1 and 64 UTF-8 bytes."
                )


@dataclass
class InlineKeyboardMarkup(TelegramObject):
    inline_keyboard: list[list[InlineKeyboardButton]]


@dataclass
class ReplyKeyboardRemove(TelegramObject):
    remove_keyboard: bool = True
