"""LangChain tools for POPCORN, the witness service at 767-2676.com.

Free tools (no wallet, no payment):

- ``popcorn_sample``: check the published October 14, 2026 sample receipt
  and a changed-digest control.
- ``popcorn_catalog``: read the live catalog, the offer, and the
  published verification keys.
- ``popcorn_hash``: hash public bytes on the server. Hash private work
  locally instead; submitted text reaches the server.
- ``popcorn_verify``: verify a time or witness receipt against a
  caller-trusted JWKS and expected values.
- ``popcorn_verify_v2``: verify leTAIN TAIN 2.0 evidence against the
  keys published by the issuer.

Paid tools (off by default):

- ``popcorn_time`` and ``popcorn_witness`` each cost $0.001, a tenth of
  a penny, paid in USDC on Base through x402. They are included only
  when the caller passes ``allow_paid_tools=True`` to :func:`get_tools`
  (or sets the tool's own ``allow_paid`` field), and calling one while
  it is off raises :class:`PopcornPaidToolDisabledError`. Paying needs
  an x402-capable wallet and the owner's explicit authorization for the
  payment. This package never pays on its own.

A receipt is evidence, not permission. A POPCORN receipt witnesses only
that the node received a fingerprint within a stated interval.
Verification depends on accepting the node's key and clock.
"""

from __future__ import annotations

from typing import Any, Optional, Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from langchain_popcorn.client import (
    PopcornMCPClient,
    PopcornPaidToolDisabledError,
)

PAID_TOOL_PRICE_NOTE = (
    "This is a paid POPCORN tool. It costs $0.001, a tenth of a penny, "
    "paid in USDC on Base through x402, and it needs the owner's "
    "explicit authorization for the payment."
)


class _NoInput(BaseModel):
    """A tool that takes no arguments."""


class PopcornHashInput(BaseModel):
    payload_text: Optional[str] = Field(
        default=None,
        description=(
            "Public text to hash on the server. Submitted text reaches "
            "the server, so hash private work locally instead. Give one "
            "of payload_text or payload_base64url."
        ),
    )
    payload_base64url: Optional[str] = Field(
        default=None,
        description=(
            "Public bytes to hash, as base64url. Give one of "
            "payload_text or payload_base64url."
        ),
    )


class PopcornVerifyInput(BaseModel):
    receipt_type: str = Field(
        description="The kind of receipt being verified: 'time' or 'witness'."
    )
    response: dict = Field(
        description="The receipt response to verify, as returned by the time or witness call."
    )
    jwks: dict = Field(
        description="The JWKS you trust, holding the keys the receipt signature is checked against."
    )
    verification: dict = Field(
        description="The expected values the receipt is checked against."
    )


class PopcornVerifyV2Input(BaseModel):
    response: dict = Field(
        description="The TAIN 2.0 receipt response to verify. Send a digest, never private work."
    )
    jwks: dict = Field(
        description=(
            "Accepted to match the call shape. The check replaces it "
            "with the published keys fetched from the fixed POPCORN "
            "issuer address."
        )
    )
    expected_nonce: str = Field(
        description="The nonce the receipt must carry."
    )
    expected_payload_digest: str = Field(
        description="The payload digest the receipt must carry."
    )
    expected_node_id: Optional[str] = Field(
        default=None, description="Optional. The node id the receipt must carry."
    )
    max_clock_accuracy_radius_ms: Optional[int] = Field(
        default=None,
        description="Optional. The largest clock accuracy radius, in milliseconds, the check accepts.",
    )


class PopcornTimeInput(BaseModel):
    freshness_ms: Optional[int] = Field(
        default=None,
        description="Optional freshness window, in milliseconds, for the signed time.",
    )


class PopcornWitnessInput(BaseModel):
    digest: str = Field(
        description="The payload digest to witness. Send a digest, never the raw work."
    )
    nonce: str = Field(description="A nonce for this witness request.")
    previous_attestation_digest: Optional[str] = Field(
        default=None,
        description="Optional. The digest of the previous attestation to link to.",
    )


class _PopcornTool(BaseTool):
    """Base class wiring a LangChain tool to the POPCORN MCP client."""

    client: Any = Field(default=None, exclude=True)

    def _client(self) -> PopcornMCPClient:
        if self.client is None:
            self.client = PopcornMCPClient()
        return self.client

    def _call(self, tool_name: str, arguments: dict) -> Any:
        return self._client().call_tool(tool_name, arguments)


class PopcornSampleTool(_PopcornTool):
    name: str = "popcorn_sample"
    description: str = (
        "Check the public October 14, 2026 POPCORN sample receipt and a "
        "changed-digest control. Free. No inputs, no wallet, no payment. "
        "Historical evidence, not a fresh clock."
    )
    args_schema: Type[BaseModel] = _NoInput

    def _run(self, **kwargs: Any) -> Any:
        return self._call("popcorn_sample", {})


class PopcornCatalogTool(_PopcornTool):
    name: str = "popcorn_catalog"
    description: str = (
        "Read the POPCORN live catalog, the offer, and the published "
        "verification keys. Free; no payment."
    )
    args_schema: Type[BaseModel] = _NoInput

    def _run(self, **kwargs: Any) -> Any:
        return self._call("popcorn_catalog", {})


class PopcornHashTool(_PopcornTool):
    name: str = "popcorn_hash"
    description: str = (
        "Hash public bytes on the POPCORN server and return the SHA-256 "
        "digest. Free. Submitted text reaches the server, so hash "
        "private work locally instead."
    )
    args_schema: Type[BaseModel] = PopcornHashInput

    def _run(
        self,
        payload_text: Optional[str] = None,
        payload_base64url: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        if (payload_text is None) == (payload_base64url is None):
            raise ValueError(
                "Give exactly one of payload_text or payload_base64url."
            )
        arguments = {}
        if payload_text is not None:
            arguments["payload_text"] = payload_text
        if payload_base64url is not None:
            arguments["payload_base64url"] = payload_base64url
        return self._call("popcorn_hash", arguments)


class PopcornVerifyTool(_PopcornTool):
    name: str = "popcorn_verify"
    description: str = (
        "Verify a POPCORN time or witness receipt using a caller-trusted "
        "JWKS and expected values. Free; no payment. Caller keys do not "
        "establish issuer identity, and a signature grants no authority. "
        "Verification depends on accepting the node's key and clock."
    )
    args_schema: Type[BaseModel] = PopcornVerifyInput

    def _run(
        self,
        receipt_type: str,
        response: dict,
        jwks: dict,
        verification: dict,
        **kwargs: Any,
    ) -> Any:
        return self._call(
            "popcorn_verify",
            {
                "receipt_type": receipt_type,
                "response": response,
                "jwks": jwks,
                "verification": verification,
            },
        )


class PopcornVerifyV2Tool(_PopcornTool):
    name: str = "popcorn_verify_v2"
    description: str = (
        "Verify leTAIN TAIN 2.0 evidence against the keys published by "
        "the POPCORN issuer. Free. Does not grant authority, establish "
        "current time, or verify settlement on chain."
    )
    args_schema: Type[BaseModel] = PopcornVerifyV2Input

    def _run(
        self,
        response: dict,
        jwks: dict,
        expected_nonce: str,
        expected_payload_digest: str,
        expected_node_id: Optional[str] = None,
        max_clock_accuracy_radius_ms: Optional[int] = None,
        **kwargs: Any,
    ) -> Any:
        arguments: dict[str, Any] = {
            "response": response,
            "jwks": jwks,
            "expected_nonce": expected_nonce,
            "expected_payload_digest": expected_payload_digest,
        }
        if expected_node_id is not None:
            arguments["expected_node_id"] = expected_node_id
        if max_clock_accuracy_radius_ms is not None:
            arguments["max_clock_accuracy_radius_ms"] = (
                max_clock_accuracy_radius_ms
            )
        return self._call("popcorn_verify_v2", arguments)


class _PaidPopcornTool(_PopcornTool):
    allow_paid: bool = Field(
        default=False,
        description=(
            "Explicit opt-in for paid POPCORN calls. Defaults to off. "
            + PAID_TOOL_PRICE_NOTE
        ),
    )

    def _require_paid_allowed(self, tool_name: str) -> None:
        if not self.allow_paid:
            raise PopcornPaidToolDisabledError(
                f"{tool_name} is a paid tool and paid tools are off. "
                + PAID_TOOL_PRICE_NOTE
                + " Set allow_paid=True only with that authorization."
            )


class PopcornTimeTool(_PaidPopcornTool):
    name: str = "popcorn_time"
    description: str = (
        "Buy a fresh signed time anchor from POPCORN. " + PAID_TOOL_PRICE_NOTE
    )
    args_schema: Type[BaseModel] = PopcornTimeInput

    def _run(self, freshness_ms: Optional[int] = None, **kwargs: Any) -> Any:
        self._require_paid_allowed("popcorn_time")
        arguments = {}
        if freshness_ms is not None:
            arguments["freshness_ms"] = freshness_ms
        return self._call("popcorn_time", arguments)


class PopcornWitnessTool(_PaidPopcornTool):
    name: str = "popcorn_witness"
    description: str = (
        "Buy a fresh POPCORN witness receipt for a payload digest. "
        "A receipt witnesses only that the node received a fingerprint "
        "within a stated interval. " + PAID_TOOL_PRICE_NOTE
    )
    args_schema: Type[BaseModel] = PopcornWitnessInput

    def _run(
        self,
        digest: str,
        nonce: str,
        previous_attestation_digest: Optional[str] = None,
        **kwargs: Any,
    ) -> Any:
        self._require_paid_allowed("popcorn_witness")
        arguments: dict[str, Any] = {"digest": digest, "nonce": nonce}
        if previous_attestation_digest is not None:
            arguments["previous_attestation_digest"] = (
                previous_attestation_digest
            )
        return self._call("popcorn_witness", arguments)


def get_tools(
    client: Optional[PopcornMCPClient] = None,
    allow_paid_tools: bool = False,
) -> list:
    """Return the POPCORN LangChain tools.

    The five free tools are always returned. The two paid tools are
    returned only when ``allow_paid_tools`` is True, and each paid tool
    also carries the flag on itself, so a paid call made while the flag
    is off fails with a clear error instead of spending.
    """
    client = client or PopcornMCPClient()
    tools: list = [
        PopcornSampleTool(client=client),
        PopcornCatalogTool(client=client),
        PopcornHashTool(client=client),
        PopcornVerifyTool(client=client),
        PopcornVerifyV2Tool(client=client),
    ]
    if allow_paid_tools:
        tools.append(PopcornTimeTool(client=client, allow_paid=True))
        tools.append(PopcornWitnessTool(client=client, allow_paid=True))
    return tools
