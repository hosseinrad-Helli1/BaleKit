
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .base import TelegramObject
from .user import User


class ChatMember(TelegramObject):
    """Base class for Bale chat members."""

    @classmethod
    def from_dict(cls, data):
        if data is None:
            return None

        if not isinstance(data, Mapping):
            raise TypeError("ChatMember data must be a dictionary.")

        if cls is ChatMember:
            status = data.get("status")

            member_types = {
                "creator": ChatMemberOwner,
                "administrator": ChatMemberAdministrator,
                "member": ChatMemberMember,
                "restricted": ChatMemberRestricted,
            }

            member_class = member_types.get(status)

            if member_class is None:
                raise ValueError(
                    f"Unknown ChatMember status: {status!r}"
                )

            return member_class.from_dict(dict(data))

        return super().from_dict(data)


@dataclass
class ChatMemberOwner(ChatMember):
    status: str
    user: User


@dataclass
class ChatMemberAdministrator(ChatMember):
    status: str
    user: User

    can_delete_messages: bool
    can_manage_video_chats: bool
    can_restrict_members: bool
    can_promote_members: bool
    can_change_info: bool
    can_invite_users: bool

    can_post_stories: bool
    can_post_messages: bool | None = None
    can_edit_messages: bool | None = None
    can_pin_messages: bool | None = None


@dataclass
class ChatMemberMember(ChatMember):
    status: str
    user: User


@dataclass
class ChatMemberRestricted(ChatMember):
    status: str
    user: User
    is_member: bool

    can_send_messages: bool
    can_send_audios: bool
    can_send_documents: bool
    can_send_photos: bool
    can_send_videos: bool
    can_change_info: bool
    can_invite_users: bool
    can_pin_messages: bool
