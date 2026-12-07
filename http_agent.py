import os
import asyncio
import json

from dotenv import load_dotenv
from groq import AsyncGroq
from mcp import Client

load_dotenv()

MODEL = "openai/gpt-oss-20b"

MCP_URL = "http://127.0.0.1:8000/mcp"


# ----------------------------------
# 1. CONVERT MCP TOOLS FOR GROQ
# ----------------------------------

def convert_tools(mcp_tools):

    groq_tools = []

    for tool in mcp_tools:

        groq_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.input_schema
            }
        })

    return groq_tools


# ----------------------------------
# 2. FORMAT MCP TOOL RESULT
# ----------------------------------

def format_result(result):

    if result.is_error:
        return "Tool execution failed."

    if result.structured_content is not None:
        return json.dumps(
            result.structured_content,
            default=str
        )

    return "\n".join(
        content.text
        for content in result.content
        if isinstance(content, TextContent)
    ) or "No textual result returned."


# ----------------------------------
# 3. MAIN AGENT
# ----------------------------------

async def main():

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is missing")

    groq = AsyncGroq()

    # Connect to HTTP MCP Server
    async with Client(MCP_URL) as mcp_client:

        print("Connected to HTTP MCP Server!")

        # Discover available tools
        response = await mcp_client.list_tools()

        available_tools = {
            tool.name: tool
            for tool in response.tools
        }

        print("\nAvailable MCP Tools:")

        for tool in response.tools:
            print("-", tool.name)

        # Convert MCP tools into Groq format
        groq_tools = convert_tools(response.tools)

        # User input
        user_query = input("\nAsk AI: ")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a calculator AI assistant. "
                    "Use available MCP tools for calculations. "
                    "Never invent tool results."
                )
            },
            {
                "role": "user",
                "content": user_query
            }
        ]

        # ----------------------------------
        # 4. AGENT LOOP
        # ----------------------------------

        for iteration in range(5):

            response = await groq.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # Check if LLM requested a tool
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

            # Execute requested tools
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\nExecuting MCP Tool: {tool_name}")
                print("Arguments:", arguments)

                # Validate tool name
                if tool_name not in available_tools:

                    tool_output = "Error: Unknown MCP tool."

                else:

                    try:

                        # Execute through HTTP MCP Client
                        result = await mcp_client.call_tool(
                            tool_name,
                            arguments=arguments
                        )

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