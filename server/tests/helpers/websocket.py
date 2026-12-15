import json
from contextlib import asynccontextmanager

from asgiref.testing import ApplicationCommunicator

from server.app import app

PROTOCOL = "graphql-transport-ws"


async def send(socket, **frame):
    await socket.send_input({"type": "websocket.receive", "text": json.dumps(frame)})


async def receive(socket):
    event = await socket.receive_output(timeout=5)
    assert event["type"] == "websocket.send", event
    return json.loads(event["text"])


@asynccontextmanager
async def subscribe(token, query):
    socket = ApplicationCommunicator(
        app,
        {
            "type": "websocket",
            "scheme": "wss",
            "path": "/api",
            "query_string": b"",
            "headers": [(b"sec-websocket-protocol", PROTOCOL.encode())],
            "subprotocols": [PROTOCOL],
            "client": ("127.0.0.1", 12345),
            "server": ("test.invalid", 443),
        },
    )
    await socket.send_input({"type": "websocket.connect"})
    accepted = await socket.receive_output(timeout=5)
    assert accepted["type"] == "websocket.accept"
    assert accepted["subprotocol"] == PROTOCOL
    try:
        params = {"Authorization": f"Bearer {token}"} if token else {}
        await send(socket, type="connection_init", payload=params)
        assert (await receive(socket))["type"] == "connection_ack"
        await send(socket, type="subscribe", id="1", payload={"query": query})
        yield socket
    finally:
        await socket.send_input({"type": "websocket.disconnect", "code": 1000})
        await socket.wait(timeout=5)
