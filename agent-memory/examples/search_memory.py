"""Example: Search for relevant memories."""
import sys
sys.path.insert(0, ".")

from src.memory_service import MemoryService

svc = MemoryService()

query = "What package manager does the user prefer?"
result = svc.search(query, user_id="jay", top_k=5)

print(f"Search: {query}")
for item in result.get("results", []):
    print(f"  [{item['score']:.2f}] {item['memory']}")

svc.close()
