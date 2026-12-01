"""Real MCP protocol over stdio, without credentials; plus authentication failures."""

import asyncio
import json
import os
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import google_auth

ROOT = Path(__file__).resolve().parents[1]


async def talk(private_dir: Path):
    env = {**os.environ, "GOOGLE_PRIVATE_DIR": str(private_dir)}
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")], env=env, cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]
            prompts = [p.name for p in (await s.list_prompts()).prompts]
            call = await s.call_tool("list_events", {"days_ahead": 1})
            return tools, prompts, call


def test_stdio_discovery_and_clean_auth_error(tmp_path):
    tools, prompts, call = asyncio.run(talk(tmp_path))
    assert len(tools) == 7 and "validate_plan" in tools and prompts == ["deadline_guardian"]
    text = " ".join(getattr(c, "text", "") for c in call.content)
    assert call.isError and "setup_auth.py" in text
    assert not any(s in text for s in ("refresh_token", "client_secret", "Traceback"))


def test_missing_invalid_and_misconfigured_credentials(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_PRIVATE_DIR", str(tmp_path))
    with pytest.raises(google_auth.CredentialsError, match="not found"):
        google_auth.load_credentials()
    (tmp_path / "token.json").write_text(json.dumps({"nonsense": True}), encoding="utf-8")
    with pytest.raises(google_auth.CredentialsError, match="not a valid token"):
        google_auth.load_credentials()
    monkeypatch.setenv("GOOGLE_PRIVATE_DIR", str(tmp_path / "token.json"))
    with pytest.raises(google_auth.CredentialsError, match="folder"):
        google_auth.load_credentials()
