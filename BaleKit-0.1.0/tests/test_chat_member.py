
import pytest

from balekit.types import (
    ChatMember,
    ChatMemberOwner,
    ChatMemberAdministrator,
    ChatMemberMember,
    ChatMemberRestricted,
)


def sample_user():
    return {
        "id": 123456,
        "is_bot": False,
        "first_name": "Ali",
    }


def test_owner_conversion():
    member = ChatMember.from_dict({
        "status": "creator",
        "user": sample_user(),
    })

    assert isinstance(member, ChatMemberOwner)
    assert member.status == "creator"
    assert member.user.first_name == "Ali"


def test_administrator_conversion():
    member = ChatMember.from_dict({
        "status": "administrator",
        "user": sample_user(),
        **sample_administrator_fields(),
        "can_change_info": True,
        "can_invite_users": False,
    })

    assert isinstance(member, ChatMemberAdministrator)
    assert member.can_delete_messages is True
    assert member.can_change_info is True
    assert member.can_invite_users is False


def test_regular_member_conversion():
    member = ChatMember.from_dict({
        "status": "member",
        "user": sample_user(),
    })

    assert isinstance(member, ChatMemberMember)
    assert member.user.id == 123456


def test_restricted_member_conversion():
    member = ChatMember.from_dict({
        "status": "restricted",
        "user": sample_user(),
        **sample_restricted_fields(),
    })

    assert isinstance(member, ChatMemberRestricted)
    assert member.is_member is True
    assert member.can_send_messages is False
    assert member.can_send_photos is True


def test_unknown_status():
    with pytest.raises(ValueError):
        ChatMember.from_dict({
            "status": "unknown",
            "user": sample_user(),
        })


def test_nested_user_serialization():
    member = ChatMember.from_dict({
        "status": "administrator",
        "user": sample_user(),
        **sample_administrator_fields(),
    })

    result = member.to_dict()

    assert result["status"] == "administrator"
    assert result["user"]["id"] == 123456
    assert result["can_delete_messages"] is True


def test_unknown_fields_preserved():
    member = ChatMember.from_dict({
        "status": "member",
        "user": sample_user(),
        "future_field": "test",
    })

    assert member.extra_data["future_field"] == "test"
    assert member.to_dict()["future_field"] == "test"

def sample_administrator_fields():
    return {
        "can_delete_messages": True,
        "can_manage_video_chats": False,
        "can_restrict_members": False,
        "can_promote_members": False,
        "can_change_info": True,
        "can_invite_users": False,
        "can_post_stories": False,
    }


def sample_restricted_fields():
    return {
        "is_member": True,
        "can_send_messages": False,
        "can_send_audios": False,
        "can_send_documents": False,
        "can_send_photos": True,
        "can_send_videos": False,
        "can_change_info": False,
        "can_invite_users": False,
        "can_pin_messages": False,
    }