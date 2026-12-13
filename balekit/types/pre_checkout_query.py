
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from .base import TelegramObject
from .user import User


@dataclass
class PreCheckoutQuery(TelegramObject):
    __api_field_map__: ClassVar[dict[str, str]] = {
        "from_user": "from"
    }

    id: str
    from_user: User
    currency: str
    total_amount: int
    invoice_payload: str
