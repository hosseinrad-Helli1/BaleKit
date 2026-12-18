
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class User(TelegramObject):
    id: int | None = None
    is_bot: bool = False
    first_name: str = ""
    last_name: str | None = None
    username: str | None = None
    language_code: str | None = None
    can_join_groups: bool | None = None
