
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class WebAppInfo(TelegramObject):
    url: str


@dataclass
class CopyTextButton(TelegramObject):
    text: str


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


@dataclass
class InlineKeyboardMarkup(TelegramObject):
    inline_keyboard: list[list[InlineKeyboardButton]]


@dataclass
class ReplyKeyboardRemove(TelegramObject):
    remove_keyboard: bool = True
