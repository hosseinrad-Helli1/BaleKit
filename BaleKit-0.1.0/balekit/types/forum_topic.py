from __future__ import annotations

from dataclasses import dataclass

from .base import TelegramObject


@dataclass
class ForumTopic(TelegramObject):
    """A forum topic returned by Bale's topic API."""

    message_thread_id: int
    name: str


@dataclass
class ForumTopicCreated(TelegramObject):
    """Service-message payload for a newly created forum topic.

    The supplied Bale reference names this object but does not enumerate its
    fields in the captured section. Unknown fields are therefore preserved
    through TelegramObject.extra_data instead of being guessed here.
    """
    pass
