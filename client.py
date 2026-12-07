import asyncio

from mcp import ClientSessionGroup, StdioServerParameters
from mcp.types import TextContent


async def main():

    # Configure Calculator Server
    calculator_server = StdioServerParameters(
        command="uv",
        args=["run", "python", "server.py"]
    )

    # Configure Text Server
    text_server = StdioServerParameters(
        command="uv",
        args=["run", "python", "text_server.py"]
    )

    # Manage multiple MCP connections
    async with ClientSessionGroup() as group:

        # Connect to both servers
        await group.connect_to_server(calculator_server)

        await group.connect_to_server(text_server)

        print("Connected to Multiple MCP Servers!")

        # Discover all available tools
        print("\n--- AVAILABLE TOOLS ---")

        for name, tool in group.tools.items():
            print(f"{name}: {tool.description}")

        # Execute Calculator Server tool
        print("\n--- CALCULATOR SERVER ---")

        result = await group.call_tool(
            "add",
            {
                "a": 10,
                "b": 20
            }
        )

        for content in result.content:
            if isinstance(content, TextContent):
                print("Addition:", content.text)

        # Execute Text Server tool
        print("\n--- TEXT SERVER ---")

        result = await group.call_tool(
            "count_words",
            {
                "text": "MCP connects AI applications with external tools"
            }
        )

        for content in result.content:
            if isinstance(content, TextContent):
                print("Word Count:", content.text)


if __name__ == "__main__":
    asyncio.run(main())