"""Example: Add memories from a conversation."""
import sys
sys.path.insert(0, ".")

from src.memory_service import MemoryService

svc = MemoryService()

# Simulate a conversation
messages = [
    {"role": "user", "content": "I prefer strict TypeScript with no any types."},
    {"role": "assistant", "content": "Got it, I'll use strict TypeScript mode."},
    {"role": "user", "content": "My project uses pnpm as the package manager."},
]

result = svc.add(messages, user_id="jay")
print("Added memories:")
for item in result.get("results", []):
    print(f"  [{item['event']}] {item['memory']}")

svc.close()
