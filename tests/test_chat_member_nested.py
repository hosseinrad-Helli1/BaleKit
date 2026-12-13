
from dataclasses import dataclass

from balekit.types import (
    ChatMember,
    ChatMemberAdministrator,
    ChatMemberMember,
)
from balekit.types.base import TelegramObject


@dataclass
class MemberContainer(TelegramObject):
    members: list[ChatMember]


@dataclass
class SingleMemberContainer(TelegramObject):
    member: ChatMember | None = None


def sample_user(user_id):
    return {
        "id": user_id,
        "is_bot": False,
        "first_name": "Ali",
    }


def test_chat_member_list_conversion():
    obj = MemberContainer.from_dict({
        "members": [
            {
                "status": "administrator",
                "user": sample_user(100),
                **sample_admin_fields(),
            },
            {
                "status": "member",
                "user": sample_user(200),
            },
        ]
    })

    assert len(obj.members) == 2

    assert isinstance(
        obj.members[0],
        ChatMemberAdministrator
    )

    assert isinstance(
        obj.members[1],
        ChatMemberMember
    )

    assert obj.members[0].user.id == 100
    assert obj.members[1].user.id == 200


def test_optional_chat_member_conversion():
    obj = SingleMemberContainer.from_dict({
        "member": {
            "status": "administrator",
            "user": sample_user(300),
            **sample_admin_fields(),
        }
    })

    assert isinstance(
        obj.member,
        ChatMemberAdministrator
    )

    assert obj.member.user.id == 300


def test_optional_chat_member_none():
    obj = SingleMemberContainer.from_dict({
        "member": None
    })

    assert obj.member is None

def sample_admin_fields():
    return {
        "can_delete_messages": True,
        "can_manage_video_chats": False,
        "can_restrict_members": False,
        "can_promote_members": False,
        "can_change_info": False,
        "can_invite_users": False,
        "can_post_stories": False,
    }