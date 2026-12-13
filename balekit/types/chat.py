
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class Chat(TelegramObject):
    id: int
    type: str
    title: str | None = None
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


@dataclass
class ChatFullInfo(Chat):
    photo: ChatPhoto | None = None
    bio: str | None = None
    description: str | None = None
    invite_link: str | None = None
    linked_chat_id: str | None = None


@dataclass
class ChatPhoto(TelegramObject):
    small_file_id: str | None = None
    small_file_unique_id: str | None = None
    big_file_id: str | None = None
    big_file_unique_id: str | None = None
