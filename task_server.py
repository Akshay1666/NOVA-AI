
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from mcp.server.fastmcp import FastMCP


# Initialize MCP Server
mcp = FastMCP("NOVA Task Management Server")

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "nova.db"


# Database connection
def get_connection():
    return sqlite3.connect(DB_PATH)


# Create tables
def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


initialize_database()


# TOOL 1: Create Task
@mcp.tool()
def create_task(title: str, description: str = "") -> dict:
    """Create a new task in NOVA database."""

    if not title.strip():
        raise ValueError("Task title cannot be empty.")

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, status, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                title.strip(),
                description.strip(),
                "pending",
                datetime.now(timezone.utc).isoformat()
            )
        )

        return {
            "message": "Task created successfully",
            "task_id": cursor.lastrowid,
            "title": title,
            "status": "pending"
        }


# TOOL 2: Get Tasks
@mcp.tool()
def get_tasks(status: str = "all") -> list[dict]:
    """Get all tasks or filter by pending/completed status."""

    if status not in ["all", "pending", "completed"]:
        raise ValueError("Status must be all, pending or completed.")

    with get_connection() as conn:

        conn.row_factory = sqlite3.Row

        if status == "all":
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY id DESC"
            ).fetchall()

        else:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY id DESC",
                (status,)
            ).fetchall()

        return [dict(row) for row in rows]


# TOOL 3: Save Note
@mcp.tool()
def save_note(title: str, content: str) -> dict:
    """Save a personal note in NOVA database."""

    if not title.strip() or not content.strip():
        raise ValueError("Title and content cannot be empty.")

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO notes (title, content, created_at)
            VALUES (?, ?, ?)
            """,
            (
                title.strip(),
                content.strip(),
                datetime.now(timezone.utc).isoformat()
            )
        )

        return {
            "message": "Note saved successfully",
            "note_id": cursor.lastrowid,
            "title": title
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")
