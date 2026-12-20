"""Optional SDK checks. Run from samples/python as a module."""

import asyncio
import socket
import sys
from contextlib import closing
from uuid import uuid4

from coordination.contract_net import Call, Ledger, Round
from coordination.contract_transport import solicit


def proposal(contract):
    return {
        "contract": contract,
        "decision": "bid",
        "cost_tokens": 50,
        "eta_s": 4,
        "requires": [],
        "p_success": 0.75,
    }


def serve_mcp():
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("contracts")

    @server.tool()
    def contract_bid(
        contract: str,
        kind: str,
        abstract: str,
        acceptance: str,
        expires_at: int,
        max_tokens: int,
        max_seconds: int,
        bid_schema: list[str],
        context_keys: list[str],
        type: str,
    ) -> dict[str, object]:
        if type != "cfp" or kind != "sort":
            raise ValueError("Unexpected announcement")
        return proposal(contract)

    server.run(transport="stdio")


async def exercise():
    import httpx
    import uvicorn
    from a2a.server.routes.rest_routes import create_rest_routes
    from a2a.types import Message
    from google.protobuf.json_format import MessageToDict, ParseDict
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from starlette.applications import Starlette

    class Responder:
        async def on_message_send(self, params, context):
            data = MessageToDict(params.message.parts[0].data)
            if data["type"] != "cfp" or data["kind"] != "sort":
                raise ValueError("Unexpected announcement")
            return ParseDict(
                {
                    "messageId": str(uuid4()),
                    "role": "ROLE_AGENT",
                    "parts": [{"data": proposal(data["contract"])}],
                },
                Message(),
            )

    app = Starlette(routes=create_rest_routes(Responder()))
    with closing(socket.socket()) as sock:
        sock.bind(("127.0.0.1", 0))
        endpoint = f"http://127.0.0.1:{sock.getsockname()[1]}/message:send"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        serving = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            while not server.started:
                if serving.done():
                    await serving
                    raise RuntimeError("A2A listener unavailable")
                await asyncio.sleep(0.02)

            async def a2a(msg):
                async with httpx.AsyncClient(trust_env=False) as client:
                    r = await client.post(
                        endpoint, json=msg, headers={"A2A-Version": "1.0"}
                    )
                    r.raise_for_status()
                    return r.json()

            args = StdioServerParameters(
                command=sys.executable,
                args=["-m", "coordination.contract_sdk_check", "--server"],
            )
            async with (
                stdio_client(args) as streams,
                ClientSession(*streams) as session,
            ):
                await session.initialize()

                async def mcp(msg):
                    params = msg["params"]
                    result = await session.call_tool(
                        params["name"], params["arguments"]
                    )
                    return {
                        "id": msg["id"],
                        "jsonrpc": "2.0",
                        "result": result.model_dump(mode="json"),
                    }

                clock = asyncio.get_running_loop().time
                c = Call(
                    "sort",
                    "Order integers",
                    "Keep duplicates",
                    int(clock()) + 15,
                    100,
                    10,
                )
                peers = {"remote": ("a2a", a2a), "tool": ("mcp", mcp)}
                job = Round(c, {p: {"sort"} for p in peers}, Ledger(), bool)
                results = await solicit(job, peers, clock)
                if results != {"remote": "received", "tool": "received"}:
                    raise RuntimeError(results)
                print(results)
        finally:
            server.should_exit = True
            await serving


if __name__ == "__main__":
    if sys.argv[1:] == ["--server"]:
        serve_mcp()
    else:
        asyncio.run(asyncio.wait_for(exercise(), timeout=45))
