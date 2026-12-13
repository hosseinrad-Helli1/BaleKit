
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class Invoice(TelegramObject):
    title: str
    description: str
    total_amount: int


@dataclass
class LabeledPrice(TelegramObject):
    label: str
    amount: int

@dataclass
class SuccessfulPayment(TelegramObject):
    currency: str
    total_amount: int
    invoice_payload: str
    telegram_payment_charge_id: str
    provider_payment_charge_id: str
