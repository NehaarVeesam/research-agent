"""Show raw MCP responses and the document dictionary returned by the adapter."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

from app.mcp_tools import discover_model_tools, execute_mcp_tool

PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def main():
    """Discover the local tools and compare raw and normalized source reads."""
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"],
        cwd=str(PROJECT_ROOT),
        env={"RESEARCH_BACKEND": "local"},
    )

    async with Client(parameters) as client:
        # Discover tool definitions from the running server.
        discovered = await client.list_tools()

        tool_names = {tool.name for tool in discovered.tools}

        print("Discovered tools:", sorted(tool_names))

        assert {"search_sources", "read_source"} <= tool_names

        for tool in discovered.tools:
            print(f"\nTool: {tool.name}")
            print("Description:", tool.description)
            print(
                "Input schema:",
                json.dumps(tool.input_schema, indent=2),
            )

        # Invoke a tool through MCP, not through a local import.
        result = await client.call_tool(
            "read_source",
            {"source_id": "doc_1"},
        )

        if result.is_error:
            raise RuntimeError(f"MCP tool failed: {result.content}")

        # Print the response representation for this learning exercise.
        print("\nStructured content:", result.structured_content)
        print("Content blocks:", result.content)

        assert result.structured_content is not None or result.content

        model_tools = await discover_model_tools(client)

        print("\nTool definitions for Qwen:")
        print(json.dumps(model_tools, indent=2))

        tool_result = await execute_mcp_tool(
            client,
            "read_source",
            json.dumps({"source_id": "doc_1"}),
        )

        assert tool_result.get("source_id") == "doc_1", tool_result
        assert isinstance(tool_result["text"], str)

        print("\nAdapter result:")
        print(json.dumps(tool_result, indent=2))
        print("\nMCP discovery and invocation succeeded.")


if __name__ == "__main__":
    asyncio.run(main())
