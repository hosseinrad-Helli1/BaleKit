
import httpx
import pytest

from balekit import BaleClient
from balekit.types import (
    ChatMemberAdministrator,
    ChatMemberMember,
)


def sample_user(user_id):
    return {
        "id": user_id,
        "is_bot": False,
        "first_name": "Ali",
    }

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

@pytest.mark.asyncio
async def test_get_chat_administrators():
    def handler(request):
        return httpx.Response(
            200,
            json={
                "ok": True,
                "result": [
                    {
                        "status": "administrator",
                        "user": sample_user(100),
                        **sample_admin_fields(),
                    },
                    {
                        "status": "member",
                        "user": sample_user(200),
                    },
                ],
            },
        )

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )

    client = BaleClient("test-token", http_client=http)

    result = await client.getChatAdministrators(
        chat_id=123
    )

    assert len(result) == 2
    assert isinstance(result[0], ChatMemberAdministrator)
    assert isinstance(result[1], ChatMemberMember)
    assert result[0].user.id == 100
    assert result[1].user.id == 200

    await client.close()
    await http.aclose()


@pytest.mark.asyncio
async def test_get_chat_member():
    def handler(request):
        return httpx.Response(
            200,
            json={
                "ok": True,
                "result": {
                    "status": "administrator",
                    "user": sample_user(300),
                    **sample_admin_fields(),
                },
            },
        )

    http = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )

    client = BaleClient("test-token", http_client=http)

    result = await client.getChatMember(
        chat_id=123,
        user_id=300
    )

    assert isinstance(result, ChatMemberAdministrator)
    assert result.user.id == 300
    assert result.can_delete_messages is True

    await client.close()
    await http.aclose()
