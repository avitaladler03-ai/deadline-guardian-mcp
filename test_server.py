"""Classroom check (L06 step 6), run manually against the REAL account - read-only.

Starts server.py over stdio, lists its tools and calls list_events(days_ahead=1).
    uv run test_server.py
Not collected by pytest (credential-free tests live in tests/).
"""

import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
EXPECTED = {"search_emails", "read_email", "create_draft", "list_events",
            "find_free_slots", "create_event", "validate_plan"}


async def main() -> int:
    params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")],
                                   env={**os.environ}, cwd=str(HERE))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            names = [t.name for t in (await session.list_tools()).tools]
            print("tools/list ->", ", ".join(names))
            if set(names) != EXPECTED:
                print("FAIL: unexpected tool set")
                return 1
            result = await session.call_tool("list_events", {"days_ahead": 1})
            text = " ".join(getattr(c, "text", "") for c in result.content)
            print("tools/call list_events(days_ahead=1) ->", "ERROR" if result.isError else "OK")
            print(text[:2000] or "(no events)")
            return 1 if result.isError else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
