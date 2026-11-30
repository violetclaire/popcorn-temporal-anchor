"""Unit tests for langchain-popcorn.

These tests use a fake client. They never touch the network and never
call a paid POPCORN tool.
"""

import pytest

from langchain_popcorn import (
    PopcornMCPClient,
    PopcornPaidToolDisabledError,
    PopcornTimeTool,
    PopcornWitnessTool,
    get_tools,
)


class FakeClient:
    """Records calls and returns a canned result."""

    def __init__(self):
        self.calls = []

    def call_tool(self, name, arguments=None):
        self.calls.append((name, arguments or {}))
        return {"called": name, "arguments": arguments or {}}


def test_get_tools_free_by_default():
    tools = get_tools(client=FakeClient())
    names = [tool.name for tool in tools]
    assert names == [
        "popcorn_sample",
        "popcorn_catalog",
        "popcorn_hash",
        "popcorn_verify",
        "popcorn_verify_v2",
    ]


def test_get_tools_paid_only_with_opt_in():
    tools = get_tools(client=FakeClient(), allow_paid_tools=True)
    names = [tool.name for tool in tools]
    assert "popcorn_time" in names
    assert "popcorn_witness" in names


def test_sample_tool_calls_endpoint_tool():
    fake = FakeClient()
    tool = {t.name: t for t in get_tools(client=fake)}["popcorn_sample"]
    result = tool.invoke({})
    assert result == {"called": "popcorn_sample", "arguments": {}}
    assert fake.calls == [("popcorn_sample", {})]


def test_catalog_tool_calls_endpoint_tool():
    fake = FakeClient()
    tool = {t.name: t for t in get_tools(client=fake)}["popcorn_catalog"]
    result = tool.invoke({})
    assert result["called"] == "popcorn_catalog"


def test_hash_tool_passes_text():
    fake = FakeClient()
    tool = {t.name: t for t in get_tools(client=fake)}["popcorn_hash"]
    result = tool.invoke({"payload_text": "hello"})
    assert fake.calls == [("popcorn_hash", {"payload_text": "hello"})]
    assert result["called"] == "popcorn_hash"


def test_hash_tool_requires_exactly_one_input():
    tool = {t.name: t for t in get_tools(client=FakeClient())}["popcorn_hash"]
    with pytest.raises(ValueError):
        tool.invoke({})
    with pytest.raises(ValueError):
        tool.invoke({"payload_text": "a", "payload_base64url": "YQ"})


def test_verify_v2_tool_passes_expected_values():
    fake = FakeClient()
    tool = {t.name: t for t in get_tools(client=fake)}["popcorn_verify_v2"]
    tool.invoke(
        {
            "response": {"receipt": 1},
            "jwks": {"keys": []},
            "expected_nonce": "n1",
            "expected_payload_digest": "d1",
        }
    )
    assert fake.calls == [
        (
            "popcorn_verify_v2",
            {
                "response": {"receipt": 1},
                "jwks": {"keys": []},
                "expected_nonce": "n1",
                "expected_payload_digest": "d1",
            },
        )
    ]


def test_paid_time_tool_blocked_by_default():
    tool = PopcornTimeTool(client=FakeClient())
    with pytest.raises(PopcornPaidToolDisabledError) as excinfo:
        tool.invoke({})
    assert "$0.001" in str(excinfo.value)


def test_paid_witness_tool_blocked_by_default():
    tool = PopcornWitnessTool(client=FakeClient())
    with pytest.raises(PopcornPaidToolDisabledError):
        tool.invoke({"digest": "abc", "nonce": "n1"})


def test_paid_tool_with_opt_in_calls_client():
    fake = FakeClient()
    tool = PopcornTimeTool(client=fake, allow_paid=True)
    result = tool.invoke({})
    assert result["called"] == "popcorn_time"


def test_client_parses_event_stream_message():
    message = PopcornMCPClient._parse_message(
        'event: message\ndata: {"jsonrpc": "2.0", "id": 1, "result": {"ok": true}}\n\n'
    )
    assert message["result"] == {"ok": True}


def test_client_parses_plain_json_message():
    message = PopcornMCPClient._parse_message('{"result": 3}')
    assert message["result"] == 3
