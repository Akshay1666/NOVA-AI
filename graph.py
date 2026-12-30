
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent


SYSTEM_PROMPT = """
You are NOVA AI, a personal operations and developer assistant.

You have access to MCP tools for:
1. File management
2. Task management
3. Utility operations

Rules:
- Understand the user's request carefully.
- Select the appropriate tool when required.
- Use tools instead of guessing information.
- Never claim a task was completed unless the tool confirms it.
- Only use the provided workspace tools for file operations.
- Explain tool errors clearly.
- Give concise and helpful answers.
- Respond in the user's language.
"""


def create_nova_agent(tools, llm=None):

    if llm is None:
        llm = ChatOllama(
            model="qwen2.5:3b",
            temperature=0,
            num_predict=256,
            num_ctx=2048
        )

    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=SYSTEM_PROMPT
    )

    return agent
