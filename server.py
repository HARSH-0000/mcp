import os

from mcp.server.transport_security import TransportSecuritySettings
from mcp.server import MCPServer

mcp=MCPServer("calculator server")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

@mcp.resource("calculator://guide")
def calculator_guide() -> str:
    """Provide calculator usage information."""

    return """
    Calculator supports:

    1. Addition
    2. multiplication

    Use integers as inputs.
    """

@mcp.prompt("calculator://add")
def add_prompt(a: int, b: int) -> str:
    """Prompt for addition."""
    result = add(a, b)
    return f"The sum of {a} and {b} is {result}."

@mcp.prompt("calculator://multiply")
def multiply_prompt(a: int, b: int) -> str: 
    """Prompt for multiplication."""
    result = multiply(a, b)
    return f"The product of {a} and {b} is {result}."



if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000
    )