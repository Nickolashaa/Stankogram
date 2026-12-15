import pytest

from server.services.auth import AuthService


@pytest.mark.parametrize("operation", ["refresh", "logout"])
async def test_used_refresh_token_cannot_be_replayed(api, make, operation):
    user = await make.user()
    token = AuthService.generate_jwts(user.id, False).refresh_token
    cookies = api.client.cookies
    cookies.set("refresh_token", token, domain="test.invalid", path="/api")
    if operation == "refresh":
        await api.mutate("refresh {__typename}", expect="JWTs")
    else:
        await api.mutate("logout")
    cookies.set("refresh_token", token, domain="test.invalid", path="/api")
    await api.mutate("refresh {__typename}", expect="UnauthorizedError")


async def test_edit_preserves_reply_reference(api, make):
    user, chat = await make.user(), await make.chat()
    await make.participant(chat, user)
    original = await make.message(chat, user)
    reply = await make.message(chat, user, reply=original)
    edited = await api.mutate(
        """updateMessage(messageId:$id, input:{text:"edited",mentionedUserIds:[]}) {
          __typename ... on Message {text replyTo {id}}
        }""",
        user,
        declare="($id:Int!)",
        variables={"id": reply.id},
        expect="Message",
    )
    assert edited["text"] == "edited"
    assert edited["replyTo"] == {"id": original.id}
    assert (await make.messages.get(reply.id)).reply_to_message_id == original.id
