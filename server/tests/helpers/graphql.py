import json

from httpx import AsyncClient

from server.services.auth import AuthService


def access_token(user):
    return AuthService.generate_jwts(user.id, user.is_admin).access_token


class GraphQL:
    """Send one root field, checking transport and GraphQL errors separately."""

    def __init__(self, client: AsyncClient):
        self.client = client

    async def query(self, field, user=None, **options):
        return await self.execute("query", field, user, **options)

    async def mutate(self, field, user=None, **options):
        return await self.execute("mutation", field, user, **options)

    async def execute(
        self,
        operation,
        field,
        user,
        *,
        declare="",
        variables=None,
        upload=None,
        expect=None,
        error=None,
    ):
        headers = {}
        if user is not None:
            token = user if isinstance(user, str) else access_token(user)
            headers["Authorization"] = f"Bearer {token}"
        if upload:
            declare = "($file: Upload!)"
            variables = {"file": None}
        document = f"{operation}{declare} {{ {field} }}"
        body = {"query": document, "variables": variables or {}}
        if upload:
            response = await self.client.post(
                "/api",
                headers=headers,
                data={
                    "operations": json.dumps(body),
                    "map": json.dumps({"0": ["variables.file"]}),
                },
                files={"0": upload},
            )
        else:
            response = await self.client.post("/api", headers=headers, json=body)
        assert response.status_code == 200, response.text
        result = response.json()
        if error is not None:
            assert any(error in e["message"] for e in result.get("errors", [])), result
            assert not result.get("data") or all(
                value is None for value in result["data"].values()
            ), result
            return
        assert "errors" not in result, result
        (data,) = result["data"].values()
        if expect:
            assert data["__typename"] == expect, data
        return data

    async def login(self, email, password, expect="JWTs"):
        return await self.mutate(
            "login(input:$input) { __typename ... on JWTs {accessToken refreshToken}"
            " ... on IAppError {message} }",
            declare="($input: UserCredentialsIn!)",
            variables={"input": {"email": email, "password": password}},
            expect=expect,
        )

    async def send(self, user, chat_id, *, expect="Message", error=None, **values):
        return await self.mutate(
            """createMessage(input:$input) {
              __typename ... on IAppError { message }
              ... on Message {
                id text user { id } chat { id } replyTo { id text }
                attachments { id size name }
                rollCall { id deadline marks { id } }
              }
            }""",
            user,
            declare="($input: MessageIn!)",
            variables={
                "input": {
                    "chatId": chat_id,
                    "text": "Hello",
                    "mentionedUserIds": [],
                    **values,
                }
            },
            expect=expect,
            error=error,
        )


def user_input(email, group_id=None):
    return dict(
        name="Jane",
        surname="Smith",
        patronymic=None,
        email=email,
        role="STUDENT",
        isAdmin=False,
        universityGroupId=group_id,
    )
