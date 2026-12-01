
import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MCP_SERVER = (
    PROJECT_ROOT / "src" / "support_ticket_agent" / "mcp_server.py"
)


async def test_search():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP_SERVER)],
        env=dict(os.environ),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            names = [tool.name for tool in tools.tools]

            assert "search_knowledge" in names

            result = await session.call_tool(
                "search_knowledge",
                arguments={
                    "query": "My laptop battery is not charging."
                },
            )

            assert not result.is_error

            # MCPServer may return structured content.
            # An empty list means no relevant documents.
            documents = result.structured_content

            if isinstance(documents, dict):
                documents = documents.get("result", [])

            assert documents == [], (
                f"Expected no relevant documents, got {documents}"
            )

            print("MCP knowledge search test passed!")


if __name__ == "__main__":
    asyncio.run(test_search())
