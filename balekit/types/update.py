
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject
from .message import Message
from .callback_query import CallbackQuery
from .pre_checkout_query import PreCheckoutQuery


@dataclass
class Update(TelegramObject):
    update_id: int

    message: Message | None = None
    edited_message: Message | None = None
    callback_query: CallbackQuery | None = None
    pre_checkout_query: PreCheckoutQuery | None = None
