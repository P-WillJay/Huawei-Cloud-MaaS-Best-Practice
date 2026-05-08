# mem0-mcp: Agent Long-Term Memory Service

An MCP (Model Context Protocol) server that provides long-term memory capabilities for AI agents, powered by [mem0](https://github.com/mem0ai/mem0) and OpenSearch.

## Architecture

```
AI Agent (Claude / GPT / ...)
       │ MCP protocol
       ▼
┌──────────────────┐
│   mem0-mcp       │  FastMCP server exposing memory tools
└────────┬─────────┘
         │
    ┌────┴────┐
    │  mem0   │  Memory inference engine (LLM fact extraction + dedup/update/merge)
    └────┬────┘
         │
   ┌─────┴──────┐
   │ OpenSearch │  Vector store + ANN semantic search (faiss/hnsw)
   └────────────┘
```

## Features

- **Automatic fact extraction** — mem0 LLM extracts key facts from conversations, no manual structuring needed
- **Dedup & merge** — conflicting memories are automatically detected and updated
- **Semantic search** — vector similarity search via OpenSearch k-NN
- **Full lifecycle** — add, search, update, delete, history tracking
- **Multi-tenant** — scoped by `user_id` and `agent_id`
- **MCP server** — plug-and-play with Claude Desktop, Cursor, and any MCP-compatible client

## MCP Tools

| Tool | Description |
|------|-------------|
| `add_memory` | Add memories from conversation text (auto-extract facts) |
| `search_memory` | Semantic search for relevant memories |
| `get_all_memories` | List all memories for a user/agent |
| `update_memory` | Update a memory by ID |
| `delete_memory` | Delete a memory by ID |
| `get_memory_history` | View change history of a memory |

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure `.env`

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Key settings:

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENSEARCH_HOST` | OpenSearch host | `46.250.169.20` |
| `OPENSEARCH_USER` / `OPENSEARCH_PASSWORD` | Auth credentials | `admin` / `password` |
| `LLM_PROVIDER` | LLM for memory inference | `openai` |
| `LLM_MODEL` | Model name | `gpt-4o-mini` |
| `LLM_API_KEY` | API key | `sk-xxx` |
| `LLM_BASE_URL` | API base URL (for non-OpenAI providers) | `https://api.example.com/v1` |
| `EMBEDDER_MODEL` | Embedding model | `text-embedding-3-small` |
| `EMBEDDING_MODEL_DIMS` | Embedding dimensions | `1536` |

### 3. Run MCP server

```bash
python src/mem0_mcp.py
```

### 4. Configure MCP client

Add to your MCP client config (e.g. Claude Desktop `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "mem0-memory": {
      "command": "python",
      "args": ["src/mem0_mcp.py"],
      "cwd": "/path/to/agent_mem"
    }
  }
}
```

## Project Structure

```
agent_mem/
├── .env.example                  # Configuration template
├── .env                          # Actual config (gitignored)
├── pyproject.toml                # Project metadata
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── src/
│   ├── __init__.py
│   ├── config.py                 # Unified config loader (.env → mem0 MemoryConfig)
│   ├── memory_service.py         # Core service: wraps mem0 with OpenSearch 3.0 patch
│   └── mem0_mcp.py              # MCP server exposing tools
├── examples/
│   ├── add_memory.py             # Add memories from conversation
│   ├── search_memory.py          # Semantic search
│   ├── chat_with_memory.py       # Full chat flow with memory injection
│   └── memory_lifecycle.py       # Lifecycle test: add/update/delete/history/dedup
└── tests/
    └── test_memory_service.py    # Unit tests (mocked)
```

## Memory Lifecycle

```
Add ──→ Search ──→ Update ──→ History ──→ Delete
 │         │          │          │          │
 ▼         ▼          ▼          ▼          ▼
LLM extracts  ANN search  Modify content  Track changes  Remove from store
facts + dedup  + score    + re-embed      ADD/UPDATE      + cleanup
```

### Example: Add & Search

```python
from src.memory_service import MemoryService

svc = MemoryService()

# Add — mem0 LLM auto-extracts facts
svc.add([{"role": "user", "content": "I prefer strict TypeScript."}], user_id="alice")

# Search — semantic similarity
results = svc.search("coding preferences", user_id="alice")
# → [{"memory": "User prefers strict TypeScript", "score": 0.85}, ...]
```

### Example: Update & History

```python
svc.update(memory_id, "User prefers strict TypeScript with no any types")
history = svc.history(memory_id)
# → [ADD: "prefers strict TypeScript", UPDATE: "prefers strict TypeScript with no any types"]
```

## OpenSearch 3.0 Compatibility

OpenSearch 3.0+ deprecates the `nmslib` k-NN engine. This project patches mem0's `OpenSearchDB.create_col` to use `faiss` engine instead, which is compatible with OpenSearch 3.0+.

## Huawei Cloud CSS (OpenSearch) Setup

1. Create a CSS cluster with k-NN plugin enabled
2. Enable public access or VPC peering
3. Set `OPENSEARCH_HOST` to the cluster endpoint
4. For Huawei Cloud MaaS as LLM/Embedder, set `LLM_BASE_URL` and `EMBEDDER_BASE_URL` to the MaaS OpenAI-compatible endpoint

## License

MIT
