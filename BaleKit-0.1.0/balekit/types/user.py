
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
    has_main_web_app: bool | None = None
    has_topics_enabled: bool | None = None
    allows_users_to_create_topics: bool | None = None
