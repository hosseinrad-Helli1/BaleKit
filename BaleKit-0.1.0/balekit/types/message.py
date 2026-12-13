
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject
from .user import User
from .chat import Chat
from typing import ClassVar

from .media import (
    Animation,
    Audio,
    Document,
    PhotoSize,
    Video,
    Voice,
    Sticker,
)

from .contact import Contact
from .location import Location

from .keyboard import InlineKeyboardMarkup

from .payment import Invoice, SuccessfulPayment
from .webapp import WebAppData
from .forum_topic import ForumTopicCreated

@dataclass
class MessageEntity(TelegramObject):
    type: str
    offset: int
    length: int


@dataclass
class Message(TelegramObject):
    __api_field_map__: ClassVar[dict[str, str]] = {
    "from_user": "from"
    }

    message_id: int
    date: int
    chat: Chat

    from_user: User | None = None
    sender_chat: Chat | None = None

    forward_from: User | None = None
    forward_from_chat: Chat | None = None
    forward_from_message_id: int | None = None
    forward_date: int | None = None

    reply_to_message: Message | None = None
    edit_date: int | None = None
    media_group_id: str | None = None
    message_thread_id: int | None = None

    reply_markup: InlineKeyboardMarkup | None = None

    text: str | None = None
    entities: list[MessageEntity] | None = None

    caption: str | None = None
    caption_entities: list[MessageEntity] | None = None

    animation: Animation | None = None
    audio: Audio | None = None
    document: Document | None = None
    photo: list[PhotoSize] | None = None
    video: Video | None = None
    voice: Voice | None = None
    contact: Contact | None = None
    location: Location | None = None

    sticker: Sticker | None = None
    invoice: Invoice | None = None
    successful_payment: SuccessfulPayment | None = None
    web_app_data: WebAppData | None = None
    forum_topic_created: ForumTopicCreated | None = None

    new_chat_members: list[User] | None = None
    left_chat_member: User | None = None
