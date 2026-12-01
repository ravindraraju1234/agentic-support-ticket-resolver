
import asyncio
import os
import sys
from pathlib import Path

from agent_framework import MCPStdioTool
from agent_framework.ollama import OllamaChatClient
from .models import ResolutionProposal


OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://127.0.0.1:11434",
)

MCP_SERVER = Path(__file__).with_name("mcp_server.py")


async def propose_resolution(ticket: str) -> str:
    """Use an MCP knowledge tool to propose a resolution."""

    client = OllamaChatClient(
        host=OLLAMA_HOST,
        model="gemma4:12b",
    )

    agent = client.as_agent(
        name="SupportResolutionAgent",
        instructions=(
            "You are an IT support resolution assistant. "
            "Always call the search_knowledge MCP tool before "
            "proposing a resolution. "
            "Use only evidence returned by that tool. "
            "If no relevant documents are found, explain that "
            "the issue must be escalated. "
            "Cite the source document in your response. "
            "Never claim to have executed a resolution. "
            "All proposed resolutions require human approval."
            "Return your final response as a valid JSON object only. "
            "Use exactly these fields: likely_cause (string), "
            "recommended_steps (list of strings), "
            "supporting_sources (list of source filenames), "
            "requires_escalation (boolean). "
            "Do not include Markdown code fences or explanatory text "
            "outside the JSON object. "
        ),
    )

    async with MCPStdioTool(
        name="support_knowledge",
        command=sys.executable,
        args=[str(MCP_SERVER)],
        env=dict(os.environ),
    ) as knowledge_tool:

        result = await agent.run(
            ticket,
            tools=knowledge_tool,
        )

    return str(result)


async def main():
    ticket = (
        "Laptop is not connecting to the Wi-Fi network. "
    )

    print(await propose_resolution(ticket))


if __name__ == "__main__":
    asyncio.run(main())
