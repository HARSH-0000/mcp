Model Context Protocol

A hands-on Model Context Protocol (MCP) learning project built with Python. It demonstrates how to create MCP servers, expose tools/resources/prompts, connect MCP clients over stdio and Streamable HTTP, integrate an LLM with MCP tools, and package the calculator server with Docker.
Features
- Calculator MCP server with add and multiply tools.
- Calculator resource at calculator://guide.
- Calculator prompts for addition and multiplication.
- Text utilities MCP server with count_words and uppercase_text tools, plus a text guide resource.
- MCP clients that discover and call tools, read resources, and retrieve prompts.
- Groq-powered AI agent that selects and calls MCP tools based on a natural-language request.
- Multiple-server example using a client session group.
- Streamable HTTP transport for connecting to a running MCP server.
- Dockerfile for packaging the calculator MCP server.

Tech stack
- Python 3.12
- MCP Python SDK (mcp)
- uv for Python environment and dependency management
- Groq API for LLM inference and tool selection
- Docker for containerizing the calculator MCP server
Prerequisites
Install the following before running the project:
- Python 3.12 or later compatible with the installed MCP SDK
- uv
- Docker Desktop for the container section
- Node.js and npx if you want to use MCP Inspector
- A Groq API key for the LLM agent examples
Setup
Open a terminal in the main project directory (the folder containing server.py and pyproject.toml).

Install the project dependencies. If they are not already listed in pyproject.toml, add them with:
uv add "mcp[cli]==2.3.0" groq python-dotenv
Then synchronize the environment:
uv sync
If the project already has all required dependencies recorded in pyproject.toml, uv sync is sufficient.
Configure the Groq API key
Create a .env file in the project root:
GROQ_API_KEY=your_groq_api_key
The agent should load this file with python-dotenv (for example, from dotenv import load_dotenv; load_dotenv()) before creating the Groq client. Alternatively, set the variable in PowerShell for the current terminal session:
$env:GROQ_API_KEY="your_groq_api_key"
Never commit .env or publish your API key. Ensure .env is listed in .gitignore as well as .dockerignore.
Run the calculator MCP server over Streamable HTTP
The calculator server is configured to use Streamable HTTP. Its run configuration should look like this:
if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
    )
Start it from the project root:
uv run python server.py
The MCP endpoint is:
http://127.0.0.1:8000/mcp

The agent discovers the MCP tools and provides their schemas to Groq. The LLM can request an available tool; the Python application executes that tool through the MCP client and sends the result back to the LLM. The calculator server currently exposes addition and multiplication, not division.
Other learning examples
File	Purpose
client.py	Basic MCP client example using stdio
agent.py	Groq tool-calling example using the local stdio server flow
text_server.py	Additional MCP server exposing text utilities
multi_agent.py	Demonstrates connecting to more than one MCP server
http_client.py	Calls the calculator server over Streamable HTTP
http_agent.py	Uses Groq with the calculator server over Streamable HTTP


The stdio examples are separate learning exercises. The main server.py configuration described above runs over Streamable HTTP. If you change the server's transport, keep the corresponding client transport configuration in sync.
Docker
The root Dockerfile packages server.py as a container. Confirm that the Dockerfile installs the MCP SDK version used by the project and starts server.py.

Build the image from the main project directory, where the Dockerfile is located:
docker build -t calculator_mcp .
Run the container on host port 8001 and container port 8000:
docker run -d --name calculator-mcp -p 127.0.0.1:8001:8000 calculator_mcp
Using host port 8001 avoids a conflict if a local MCP server is already using port 8000. The endpoint for the container is:
http://127.0.0.1:8001/mcp
If your http_client.py or http_agent.py has the URL hard-coded as http://127.0.0.1:8000/mcp, change it to http://127.0.0.1:8001/mcp while testing the container.

Useful Docker commands:
# Show running containers
docker ps

# View container logs
docker logs calculator-mcp

# Follow logs continuously
docker logs -f calculator-mcp

# Stop the container
docker stop calculator-mcp

# Remove the container
docker rm calculator-mcp

# List local images
docker images
If the container name is already in use, stop and remove the old container before creating another one:
docker rm -f calculator-mcp
Security notes
- Keep API keys and other secrets out of source code and Git.
- Do not include .env in the Docker image or build context.
- For local Docker testing, bind the published host port to 127.0.0.1 as shown above.
- The example server is a learning project. Do not expose it to untrusted networks without implementing suitable authentication, authorization, TLS, and operational safeguards.
Learning topics covered
- MCP Host, Client, and Server
- Tools, Resources, and Prompts
- stdio and Streamable HTTP transports
- JSON-RPC request/response concepts
- Client-server lifecycle and capability discovery
- MCP client implementation and tool execution
- MCP + Groq tool calling
- Connecting to multiple MCP servers
- Authentication, authorization, scopes, and token security concepts
- Error handling, timeouts, retries, and cancellation
- Testing, logging, monitoring, and tracing concepts
- Local Docker containerization

Built as a practical project for learning MCP server development, client communication, LLM tool calling, and local containerization.