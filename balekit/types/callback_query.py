
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from .base import TelegramObject
from .user import User
from .message import Message


@dataclass
class CallbackQuery(TelegramObject):
    __api_field_map__: ClassVar[dict[str, str]] = {
        "from_user": "from"
    }

    id: str
    from_user: User
    message: Message | None = None
    data: str | None = None
