import os
from mem0 import Memory
from mem0.vector_stores.opensearch import OpenSearchDB
from src.config import get_memory_config, DEFAULT_USER_ID, DEFAULT_AGENT_ID

# Patch: OpenSearch 3.0+ deprecates nmslib engine, use faiss instead
_original_create_col = OpenSearchDB.create_col


def _patched_create_col(self, name, vector_size):
    import logging, time
    from opensearchpy import OpenSearch
    logger = logging.getLogger(__name__)

    index_settings = {
        "settings": {"index.knn": True},
        "mappings": {
            "properties": {
                "vector_field": {
                    "type": "knn_vector",
                    "dimension": vector_size,
                    "method": {"engine": "faiss", "name": "hnsw", "space_type": "cosinesimil"},
                },
                "payload": {"type": "object"},
                "id": {"type": "keyword"},
            }
        },
    }

    if not self.client.indices.exists(index=name):
        logger.warning(f"Creating index {name}, it might take 1-2 minutes...")
        self.client.indices.create(index=name, body=index_settings)

        max_retries = 180
        retry_count = 0
        while retry_count < max_retries:
            try:
                self.client.search(index=name, body={"query": {"match_all": {}}})
                time.sleep(1)
                logger.info(f"Index {name} is ready")
                return
            except Exception:
                retry_count += 1
                if retry_count == max_retries:
                    raise TimeoutError(f"Index {name} creation timed out after {max_retries} seconds")
                time.sleep(0.5)


OpenSearchDB.create_col = _patched_create_col


class MemoryService:
    def __init__(self):
        config = get_memory_config()
        self.m = Memory.from_config({"vector_store": config.vector_store, "llm": config.llm, "embedder": config.embedder})

    def add(self, messages, *, user_id=None, agent_id=None, metadata=None, infer=True):
        """Add memories from conversation messages.

        mem0 LLM automatically extracts key facts, deduplicates, and updates existing memories.
        """
        return self.m.add(
            messages,
            user_id=user_id or DEFAULT_USER_ID,
            agent_id=agent_id or DEFAULT_AGENT_ID,
            metadata=metadata,
            infer=infer,
        )

    def search(self, query, *, user_id=None, agent_id=None, top_k=10, threshold=0.1):
        """Semantic search for relevant memories."""
        filters = {}
        if user_id:
            filters["user_id"] = user_id
        if agent_id:
            filters["agent_id"] = agent_id
        if not filters:
            filters["user_id"] = DEFAULT_USER_ID
        return self.m.search(query, top_k=top_k, filters=filters, threshold=threshold)

    def get_all(self, *, user_id=None, agent_id=None):
        """Get all memories for a user/agent."""
        filters = {}
        if user_id:
            filters["user_id"] = user_id
        if agent_id:
            filters["agent_id"] = agent_id
        if not filters:
            filters["user_id"] = DEFAULT_USER_ID
        return self.m.get_all(filters=filters)

    def update(self, memory_id, data, metadata=None):
        """Update a memory by ID."""
        return self.m.update(memory_id, data, metadata=metadata)

    def delete(self, memory_id):
        """Delete a memory by ID."""
        return self.m.delete(memory_id)

    def delete_all(self, *, user_id=None, agent_id=None):
        """Delete all memories for a user/agent."""
        filters = {}
        if user_id:
            filters["user_id"] = user_id
        if agent_id:
            filters["agent_id"] = agent_id
        if not filters:
            filters["user_id"] = DEFAULT_USER_ID
        return self.m.delete_all(filters=filters)

    def history(self, memory_id):
        """Get change history for a memory."""
        return self.m.history(memory_id)

    def close(self):
        """Release resources."""
        self.m.close()
