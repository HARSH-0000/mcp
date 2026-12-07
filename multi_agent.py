import asyncio
import json
import os

from groq import AsyncGroq

from mcp import ClientSessionGroup, StdioServerParameters
from mcp.types import TextContent


MODEL = "openai/gpt-oss-20b"


# ---------------------------------------
# 1. CONVERT MCP TOOLS INTO GROQ TOOLS
# ---------------------------------------

def convert_mcp_tools(group):

    groq_tools = []

    for name, tool in group.tools.items():

        groq_tools.append({
            "type": "function",
            "function": {
                "name": name,
                "description": tool.description or "",
                "parameters": tool.input_schema
            }
        })

    return groq_tools


# ---------------------------------------
# 2. FORMAT MCP TOOL RESULTS
# ---------------------------------------

def format_result(result):

    if result.structured_content is not None:
        return json.dumps(
            result.structured_content,
            default=str
        )

    return "\n".join(
        item.text
        for item in result.content
        if isinstance(item, TextContent)
    ) or "No textual output returned."


# ---------------------------------------
# 3. MAIN AGENT
# ---------------------------------------

async def main():

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is missing")

    groq = AsyncGroq()

    # Calculator MCP Server
    calculator = StdioServerParameters(
        command="uv",
        args=["run", "mcp", "run", "server.py"]
    )

    # Text MCP Server
    text_server = StdioServerParameters(
        command="uv",
        args=["run", "mcp", "run", "text_server.py"]
    )

    # ---------------------------------------
    # CONNECT MULTIPLE MCP SERVERS
    # ---------------------------------------

    async with ClientSessionGroup() as group:

        await group.connect_to_server(calculator)

        await group.connect_to_server(text_server)

        print("\nConnected to all MCP Servers!")

        # Discover tools from both servers
        groq_tools = convert_mcp_tools(group)

        print("\nAvailable Tools:")

        for name in group.tools:
            print("-", name)

        # ---------------------------------------
        # USER QUERY
        # ---------------------------------------

        user_query = input("\nAsk AI: ")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are an intelligent AI assistant. "
                    "Use the available tools whenever necessary. "
                    "Never invent tool results. "
                    "Use only the tools provided to you."
                )
            },
            {
                "role": "user",
                "content": user_query
            }
        ]

        # ---------------------------------------
        # AGENT EXECUTION LOOP
        # ---------------------------------------

        for iteration in range(6):

            response = await groq.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # Check whether LLM requested a tool
            if not assistant_message.tool_calls:

                print("\nAI Response:")
                print(assistant_message.content or "")
                return

            # Preserve assistant tool-call message
            messages.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments
                        }
                    }
                    for call in assistant_message.tool_calls
                ]
            })

            # ---------------------------------------
            # EXECUTE MCP TOOLS
            # ---------------------------------------

            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\nExecuting: {tool_name}")
                print("Arguments:", arguments)

                if tool_name not in group.tools:

                    tool_output = "Error: Unknown tool."

                else:

                    try:

                        # MCP routes request to correct server
                        result = await group.call_tool(
                            tool_name,
                            arguments
                        )

                        if result.is_error:
                            tool_output = "Tool execution failed."
                        else:
                            tool_output = format_result(result)

                    except Exception as exc:

                        tool_output = f"Execution error: {exc}"

                print("Tool Result:", tool_output)

                # Send result back to LLM
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_output
                })

        print("\nMaximum tool iterations reached.")


if __name__ == "__main__":
    asyncio.run(main())