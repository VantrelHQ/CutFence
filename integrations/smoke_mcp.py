"""Round-trip both tools on a locally installed CutFence wheel with the mcp extra."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run(root):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-I", "-m", "cutfence.server", "--root", str(root.resolve())],
    )
    async with (
        stdio_client(server) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = await session.list_tools()
        assert {t.name for t in tools.tools} == {"compare_renders", "scan_render"}
        for tool, args in [
            ("compare_renders", {"reference": "base.mkv", "candidate": "bug.mkv"}),
            ("scan_render", {"video": "clean.mkv"}),
        ]:
            result = await session.call_tool(tool, args)
            assert not result.is_error, result.content
            data = json.loads(result.content[0].text)
            print(tool, data["verdict"])
            assert data["verdict"] == ("fail" if tool == "compare_renders" else "pass")
        denied = await session.call_tool("scan_render", {"video": "../other.mkv"})
        assert denied.is_error
        print("Parent path refused")


if __name__ == "__main__":
    asyncio.run(run(Path(sys.argv[1])))
