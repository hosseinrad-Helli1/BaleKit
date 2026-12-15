
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class Contact(TelegramObject):
    phone_number: str
    first_name: str
    last_name: str | None = None
    user_id: int | None = None
