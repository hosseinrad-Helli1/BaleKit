
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class MessageId(TelegramObject):
    message_id: int


@dataclass
class ResponseParameters(TelegramObject):
    retry_after: int | None = None


@dataclass
class WebhookInfo(TelegramObject):
    url: str
