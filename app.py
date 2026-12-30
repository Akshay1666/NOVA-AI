
import asyncio
import sys
from pathlib import Path
import threading
import asyncio

import streamlit as st

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, ToolMessage

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from langchain_mcp_adapters.client import MultiServerMCPClient
from agent.graph import create_nova_agent


# ---------------- CONFIGURATION ----------------

SERVERS = {
    "file_server": BASE_DIR / "mcp_servers" / "file_server.py",
    "task_server": BASE_DIR / "mcp_servers" / "task_server.py",
    "utility_server": BASE_DIR / "mcp_servers" / "utility_server.py",
}


# ---------------- PAGE CONFIG ----------------

class AsyncRunner:

    def __init__(self):
        self.loop = None
        self.ready = threading.Event()

        self.thread = threading.Thread(
            target=self._start_loop,
            daemon=True
        )

        self.thread.start()
        self.ready.wait()

    def _start_loop(self):

        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

        self.ready.set()
        self.loop.run_forever()

    def run(self, coroutine):

        future = asyncio.run_coroutine_threadsafe(
            coroutine,
            self.loop
        )

        return future.result()


@st.cache_resource
def get_async_runner():
    return AsyncRunner()




st.set_page_config(
    page_title="NOVA AI",
    page_icon="🤖",
    layout="wide"
)


# ---------------- CACHED MODEL ----------------

@st.cache_resource
def get_llm():

    return ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        num_predict=256,
        num_ctx=2048
    )


# ---------------- MCP + AGENT ----------------

async def run_nova(user_input, previous_messages):

    server_config = {}

    for name, path in SERVERS.items():

        server_config[name] = {
            "command": sys.executable,
            "args": [str(path)],
            "transport": "stdio"
        }

    client = MultiServerMCPClient(server_config)

    tools = await client.get_tools()

    llm = get_llm()

    agent = create_nova_agent(
        tools=tools,
        llm=llm
    )

    messages = previous_messages + [
        HumanMessage(content=user_input)
    ]

    response = await agent.ainvoke({
        "messages": messages
    })

    return response, len(tools)


# ---------------- SESSION STATE ----------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []

if "tool_logs" not in st.session_state:
    st.session_state.tool_logs = []


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🤖 NOVA AI")

    st.caption("Personal Operations & Developer Agent")

    st.divider()

    st.success("Ollama: Local Model")

    st.info("Model: Qwen 2.5 3B")

    st.metric("MCP Tools", "10")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.chat_history = []
        st.session_state.agent_messages = []
        st.session_state.tool_logs = []

        st.rerun()

    st.caption("Powered by LangGraph + MCP + Ollama")


# ---------------- MAIN CHAT UI ----------------

st.title("NOVA AI Assistant")

st.caption("Your local AI agent for files, tasks and utilities.")

st.divider()


# Display chat history

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input

user_input = st.chat_input("Ask NOVA anything...")


if user_input:

    # Display user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        try:

            with st.spinner("NOVA is thinking..."):

                runner = get_async_runner()

                response, total_tools = runner.run(
                    run_nova(
                        user_input,
                        st.session_state.agent_messages
                    )
                )   

                new_messages = response["messages"]

                # Preserve complete LangGraph conversation
                st.session_state.agent_messages = new_messages

                # Final assistant response
                final_message = new_messages[-1]
                answer = final_message.content

                if not isinstance(answer, str):
                    answer = str(answer)

                st.markdown(answer)

                # Collect tool execution logs
                current_logs = []

                for msg in new_messages[old_count:]:

                    if isinstance(msg, ToolMessage):

                        current_logs.append({
                            "tool": msg.name or "Unknown tool",
                            "result": str(msg.content)
                        })

                st.session_state.tool_logs = current_logs

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                st.caption(
                    f"Connected MCP tools: {total_tools}"
                )

        except Exception as error:

            error_message = f"Something went wrong: {error}"

            st.error(error_message)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": error_message
            })


# ---------------- TOOL EXECUTION LOGS ----------------

if st.session_state.tool_logs:

    st.divider()

    with st.expander("🛠️ Tool Execution Logs"):

        for log in st.session_state.tool_logs:

            st.markdown(f"**Tool:** `{log['tool']}`")

            st.code(log["result"])

