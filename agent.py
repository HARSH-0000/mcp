import asyncio
import json
import os

from groq import AsyncGroq

from mcp import Client, StdioServerParameters
from mcp.types import TextContent


MODEL = "openai/gpt-oss-20b"


# Convert MCP tool definitions into
# Groq function-calling definitions.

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


# Convert MCP tool result into text
# that can be sent back to the LLM.

def format_result(result):

    if result.structured_content is not None:
        return json.dumps(
            result.structured_content,
            ensure_ascii=False,
            default=str
        )

    return "\n".join(
        item.text
        for item in result.content
        if isinstance(item, TextContent)
    ) or "Tool returned no text."


async def main():

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY environment variable is missing")

    # Initialize Groq
    groq = AsyncGroq()

    # Configure MCP Server
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "server.py"]
    )

    # Connect to MCP Server
    async with Client(server_params) as mcp_client:

        print("Connected to MCP Server!")

        # STEP 1: Discover MCP tools
        response = await mcp_client.list_tools()

        available_tools = {
            tool.name: tool
            for tool in response.tools
        }

        print("Available tools:", list(available_tools))

        # STEP 2: Convert MCP tools for Groq
        groq_tools = convert_tools(response.tools)

        # STEP 3: User query
        user_query = input("\nAsk something: ")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful calculator assistant. "
                    "Use available calculator tools whenever "
                    "the user asks for calculations. "
                    "Never invent tool results."
                )
            },
            {
                "role": "user",
                "content": user_query
            }
        ]

        # STEP 4: LLM tool-calling loop
        for _ in range(5):

            completion = await groq.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto"
            )

            assistant_message = completion.choices[0].message

            # Preserve assistant response in conversation
            assistant_payload = {
                "role": "assistant",
                "content": assistant_message.content
            }

            if assistant_message.tool_calls:

                assistant_payload["tool_calls"] = [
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

            messages.append(assistant_payload)

            # STEP 5: Check whether LLM requested a tool
            if not assistant_message.tool_calls:

                print("\nAI Response:")
                print(assistant_message.content or "")
                return

            # STEP 6: Execute requested MCP tools
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\nExecuting MCP Tool: {tool_name}")
                print("Arguments:", arguments)

                # Allow only tools discovered from this server
                if tool_name not in available_tools:

                    tool_output = "Error: Unknown tool."

                else:

                    try:
                        result = await mcp_client.call_tool(
                            tool_name,
                            arguments=arguments
                        )

                        if result.is_error:
                            tool_output = "Tool execution failed."
                        else:
                            tool_output = format_result(result)

                    except Exception as exc:
                        tool_output = f"Tool execution error: {exc}"

                print("Tool Result:", tool_output)

                # STEP 7: Send tool result back to LLM
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_output
                })

        print("Maximum tool iterations reached.")


if __name__ == "__main__":
    asyncio.run(main())