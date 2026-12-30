
import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient
from agent.graph import create_nova_agent


BASE_DIR = Path(__file__).resolve().parent

SERVERS = {
    "file_server": BASE_DIR / "mcp_servers" / "file_server.py",
    "task_server": BASE_DIR / "mcp_servers" / "task_server.py",
    "utility_server": BASE_DIR / "mcp_servers" / "utility_server.py",
}


async def main():

    server_config = {}

    for name, path in SERVERS.items():
        server_config[name] = {
            "command": sys.executable,
            "args": [str(path)],
            "transport": "stdio"
        }

    # Connect MCP servers
    print("\nConnecting NOVA MCP Servers...")

    client = MultiServerMCPClient(server_config)

    tools = await client.get_tools()

    print("\nAll MCP Servers Connected!")
    print(f"Total Tools: {len(tools)}")

    for tool in tools:
        print(f"[{tool.name}]")

    # Initialize LangGraph agent
    print("\nInitializing LangGraph Agent...")

    agent = create_nova_agent(tools)

    print("\nNOVA AI Agent Ready!")
    print("Type 'exit' to stop.\n")

    # Interactive chat
    while True:

        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("NOVA: Goodbye!")
            break

        if not user_input:
            continue

        try:

            response = await agent.ainvoke({
                "messages": [
                    {"role": "user", "content": user_input}
                ]
            })

            final_message = response["messages"][-1]

            print("\nNOVA:", final_message.content, "\n")

        except Exception as error:
            print("\nAgent Error:", error, "\n")


if __name__ == "__main__":
    asyncio.run(main())
