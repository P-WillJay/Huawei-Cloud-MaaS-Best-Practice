import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP
from src.memory_service import MemoryService

mcp = FastMCP("mem0-memory")

svc = MemoryService()


@mcp.tool()
def add_memory(messages: str, user_id: str = "", agent_id: str = "") -> str:
    """Add memories from conversation text. The LLM automatically extracts key facts, deduplicates and updates existing memories.

    Args:
        messages: Conversation content or list of messages in JSON format, e.g. '[{"role":"user","content":"I prefer dark mode"}]' or plain text.
        user_id: User ID to scope memories. Defaults to DEFAULT_USER_ID from .env.
        agent_id: Agent ID to scope memories. Defaults to DEFAULT_AGENT_ID from .env.
    """
    try:
        parsed = json.loads(messages)
        if isinstance(parsed, str):
            parsed = [{"role": "user", "content": parsed}]
    except (json.JSONDecodeError, TypeError):
        parsed = [{"role": "user", "content": messages}]

    kwargs = {}
    if user_id:
        kwargs["user_id"] = user_id
    if agent_id:
        kwargs["agent_id"] = agent_id

    result = svc.add(parsed, **kwargs)
    items = result.get("results", [])
    lines = [f"[{item['event']}] {item['memory']}" for item in items]
    return "\n".join(lines) if lines else "No new memories extracted."


@mcp.tool()
def search_memory(query: str, user_id: str = "", agent_id: str = "", top_k: int = 10) -> str:
    """Search for relevant memories by semantic similarity.

    Args:
        query: Search query text.
        user_id: Filter by user ID.
        agent_id: Filter by agent ID.
        top_k: Maximum number of results to return.
    """
    kwargs = {"top_k": top_k}
    if user_id:
        kwargs["user_id"] = user_id
    if agent_id:
        kwargs["agent_id"] = agent_id

    result = svc.search(query, **kwargs)
    items = result.get("results", [])
    if not items:
        return "No relevant memories found."
    lines = [f"[{item['score']:.2f}] {item['memory']}" for item in items]
    return "\n".join(lines)


@mcp.tool()
def get_all_memories(user_id: str = "", agent_id: str = "") -> str:
    """Get all memories for a user or agent.

    Args:
        user_id: Filter by user ID.
        agent_id: Filter by agent ID.
    """
    kwargs = {}
    if user_id:
        kwargs["user_id"] = user_id
    if agent_id:
        kwargs["agent_id"] = agent_id

    result = svc.get_all(**kwargs)
    items = result.get("results", [])
    if not items:
        return "No memories found."
    lines = [f"id={m['id']}  {m['memory']}" for m in items]
    return "\n".join(lines)


@mcp.tool()
def update_memory(memory_id: str, data: str) -> str:
    """Update a memory by ID.

    Args:
        memory_id: The memory ID to update.
        data: New content for the memory.
    """
    result = svc.update(memory_id, data)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def delete_memory(memory_id: str) -> str:
    """Delete a memory by ID.

    Args:
        memory_id: The memory ID to delete.
    """
    result = svc.delete(memory_id)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def get_memory_history(memory_id: str) -> str:
    """Get the change history of a memory.

    Args:
        memory_id: The memory ID to look up history for.
    """
    result = svc.history(memory_id)
    if not result:
        return "No history found."
    return json.dumps(result, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
