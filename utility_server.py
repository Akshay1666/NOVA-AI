
from datetime import datetime

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("NOVA Utility Server")


# TOOL 1: Calculator
@mcp.tool()
def calculator(a: float, b: float, operation: str) -> float:
    """Perform basic mathematical calculations."""

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero.")

        return a / b

    else:
        raise ValueError("Unsupported operation.")


# TOOL 2: Date and Time
@mcp.tool()
def get_datetime() -> str:
    """Get current system date and time."""

    return datetime.now().astimezone().isoformat()


# TOOL 3: Text Analyzer
@mcp.tool()
def text_analyzer(text: str) -> dict:
    """Analyze text and return word and character counts."""

    words = text.split()

    return {
        "characters": len(text),
        "characters_without_spaces": len(
            text.replace(" ", "")
        ),
        "words": len(words),
        "lines": len(text.splitlines())
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
