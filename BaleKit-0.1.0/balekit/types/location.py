
from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class Location(TelegramObject):
    longitude: float
    latitude: float
