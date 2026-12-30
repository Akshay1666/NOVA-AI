
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Initialize MCP Server
mcp = FastMCP("NOVA File Management Server")

# Restricted workspace
BASE_DIR = Path(__file__).resolve().parent.parent / "workspace"
BASE_DIR.mkdir(parents=True, exist_ok=True)


# Security: Allow access only inside workspace
def safe_path(filename: str) -> Path:
    path = (BASE_DIR / filename).resolve()

    if not path.is_relative_to(BASE_DIR.resolve()):
        raise ValueError("Access denied: Outside workspace")

    return path


# TOOL 1: List Files
@mcp.tool()
def list_files() -> list[str]:
    """List all files inside NOVA workspace."""

    return [
        str(file.relative_to(BASE_DIR))
        for file in BASE_DIR.rglob("*")
        if file.is_file()
    ]


# TOOL 2: Search Files
@mcp.tool()
def search_files(keyword: str) -> list[str]:
    """Search files by filename keyword."""

    results = []

    for file in BASE_DIR.rglob("*"):
        if file.is_file() and keyword.lower() in file.name.lower():
            results.append(str(file.relative_to(BASE_DIR)))

    return results


# TOOL 3: Read File
@mcp.tool()
def read_file(filename: str) -> str:
    """Read text content from a workspace file."""

    path = safe_path(filename)

    if not path.is_file():
        return "File not found."

    return path.read_text(encoding="utf-8")


# TOOL 4: Write File
@mcp.tool()
def write_file(filename: str, content: str) -> str:
    """Create or update a text file inside workspace."""

    path = safe_path(filename)

    if path.exists() and not path.is_file():
        raise ValueError("Target must be a file.")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

    return f"File saved successfully: {filename}"


# Start MCP Server
if __name__ == "__main__":
    mcp.run(transport="stdio")
