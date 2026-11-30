"""A small client for the POPCORN MCP endpoint.

POPCORN is the witness service at 767-2676.com, run by Violet Herod
(Briarwood). The endpoint speaks MCP over Streamable HTTP: POST a
JSON-RPC 2.0 message and read the ``data:`` line of the event-stream
response.

A POPCORN receipt witnesses only that the node received a fingerprint
within a stated interval. It does not witness agreement, authorship,
competence, completion, fairness, or payment. Verification depends on
accepting the node's key and clock.
"""

from __future__ import annotations

import json
from typing import Any, Optional

import requests

DEFAULT_MCP_URL = "https://767-2676.com/mcp"


class PopcornMCPError(RuntimeError):
    """Raised when the POPCORN MCP endpoint returns an error."""


class PopcornPaidToolDisabledError(RuntimeError):
    """Raised when a paid tool is called while paid tools are off.

    Paid POPCORN tools (popcorn_time, popcorn_witness) cost $0.001, a
    tenth of a penny, per call, paid in USDC on Base through x402. They
    run only when the owner of the calling agent has explicitly opted in
    and authorized the payment.
    """


class PopcornMCPClient:
    """Call tools on the POPCORN MCP endpoint."""

    def __init__(
        self,
        url: str = DEFAULT_MCP_URL,
        timeout: float = 30.0,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.url = url
        self.timeout = timeout
        self.session = session or requests.Session()
        self._next_id = 0

    def _rpc(self, method: str, params: Optional[dict] = None) -> Any:
        self._next_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id,
            "method": method,
            "params": params or {},
        }
        response = self.session.post(
            self.url,
            json=payload,
            headers={"Accept": "application/json, text/event-stream"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        message = self._parse_message(response.text)
        if "error" in message:
            raise PopcornMCPError(f"POPCORN MCP error: {message['error']}")
        return message.get("result")

    @staticmethod
    def _parse_message(text: str) -> dict:
        """Parse a JSON-RPC message out of an event-stream or JSON body."""
        for line in text.splitlines():
            if line.startswith("data: "):
                return json.loads(line[len("data: ") :])
        return json.loads(text)

    def list_tools(self) -> list:
        """Return the server's tool list."""
        result = self._rpc("tools/list")
        return result.get("tools", []) if isinstance(result, dict) else []

    def call_tool(self, name: str, arguments: Optional[dict] = None) -> Any:
        """Call one tool and return its structured content when present.

        Falls back to the parsed text content, then to the raw result.
        """
        result = self._rpc(
            "tools/call", {"name": name, "arguments": arguments or {}}
        )
        if not isinstance(result, dict):
            return result
        if result.get("structuredContent") is not None:
            return result["structuredContent"]
        content = result.get("content") or []
        for item in content:
            if item.get("type") == "text":
                try:
                    return json.loads(item["text"])
                except (ValueError, KeyError):
                    return item.get("text")
        return result
