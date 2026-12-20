"""Application payload adapters. Transport authentication and sessions belong to the caller."""

from dataclasses import asdict
from uuid import uuid4


def request(call, protocol):
    data = {"type": "cfp", **asdict(call)}
    mid = str(uuid4())
    if protocol == "a2a":
        return {
            "message": {
                "messageId": mid,
                "role": "ROLE_USER",
                "parts": [{"data": data}],
            }
        }
    if protocol == "mcp":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "method": "tools/call",
            "params": {"name": "contract_bid", "arguments": data},
        }
    raise ValueError("Unknown protocol")


def collect(job, agent, protocol, sent, response, now):
    """Only accept one structured bid from the authenticated peer."""
    try:
        if protocol == "a2a":
            message = response["message"]
            if message["role"] != "ROLE_AGENT" or not message["messageId"]:
                return False
            (part,) = message["parts"]
            if set(part) != {"data"}:
                return False
            original = sent["message"]["parts"][0]["data"]
            bid = part["data"]
            if type(bid) is not dict:
                return False
            bid = bid.copy()
            # Protobuf Struct encodes all numbers as doubles. Preserve schema
            # validation for fractional, nonfinite and unsafe integers.
            for field in ("cost_tokens", "eta_s"):
                number = bid.get(field)
                if (
                    type(number) is float
                    and number.is_integer()
                    and abs(number) < 2**53
                ):
                    bid[field] = int(number)
        elif protocol == "mcp":
            if (
                response["jsonrpc"] != "2.0"
                or response["id"] != sent["id"]
                or "error" in response
                or response["result"].get("isError", False)
            ):
                return False
            original = sent["params"]["arguments"]
            bid = response["result"]["structuredContent"]
        else:
            return False
        return original["contract"] == job.call.contract and job.receive(
            agent, bid, now
        )
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        return False


async def solicit(job, peers, clock):
    """Fan out over caller-provided async exchanges. Isolate a failed or silent peer."""
    import asyncio

    async def one(agent):
        wire, send = peers[agent]
        remaining = job.call.expires_at - clock()
        if remaining <= 0:
            return "expired"
        sent = request(job.call, wire)
        try:
            response = await asyncio.wait_for(send(sent), timeout=remaining)
        except TimeoutError:
            return "timeout"
        except (ValueError, OSError):
            return "unavailable"
        return (
            "received"
            if collect(job, agent, wire, sent, response, clock())
            else "invalid"
        )

    audience = [a for a in job.audience if a in peers]
    return dict(zip(audience, await asyncio.gather(*(one(a) for a in audience))))
