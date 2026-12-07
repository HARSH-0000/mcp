from mcp.server import MCPServer

mcp = MCPServer("Text Utilities")


@mcp.tool()
def count_words(text: str) -> int:
    """Count the number of words in text."""
    return len(text.split())


@mcp.tool()
def uppercase_text(text: str) -> str:
    """Convert text into uppercase."""
    return text.upper()


@mcp.resource("text://guide")
def text_guide() -> str:
    """Provide information about text utilities."""
    return """
    Available operations:

    1. Count words
    2. Convert text to uppercase
    """


if __name__ == "__main__":
    mcp.run()