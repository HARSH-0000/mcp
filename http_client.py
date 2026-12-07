import asyncio

from mcp import Client
from mcp.types import TextContent


async def main():

    # Connect to remote-style HTTP MCP Server
    async with Client(
        "http://127.0.0.1:8000/mcp"
    ) as client:

        print("Connected to MCP Server!")

        # Discover tools
        tools = await client.list_tools()

        print("\nAvailable Tools:")

        for tool in tools.tools:
            print("-", tool.name)

        # Execute addition
        result = await client.call_tool(
            "add",
            arguments={
                "a": 10,
                "b": 20
            }
        )

        print("\nTool Result:")

        for content in result.content:
            if isinstance(content, TextContent):
                print(content.text)


if __name__ == "__main__":
    asyncio.run(main())