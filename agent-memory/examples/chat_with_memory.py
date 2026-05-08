"""Example: Full chat flow with memory-augmented context."""
import sys
sys.path.insert(0, ".")

from src.memory_service import MemoryService

svc = MemoryService()
user_id = "jay"


def build_system_prompt(user_id):
    """Inject relevant memories into the system prompt."""
    memories = svc.get_all(user_id=user_id)
    facts = [m["memory"] for m in memories.get("results", [])]
    if facts:
        memory_block = "\n".join(f"- {f}" for f in facts)
        return f"You are a helpful assistant.\n\nWhat you remember about this user:\n{memory_block}"
    return "You are a helpful assistant."


# 1. Load memories and build system prompt
system_prompt = build_system_prompt(user_id)
print("=== System Prompt ===")
print(system_prompt)
print()

# 2. Simulate a new user message
user_msg = "Can you set up a new service for me?"
print(f"User: {user_msg}")

# 3. After the agent responds, store the conversation
messages = [
    {"role": "user", "content": user_msg},
    {"role": "assistant", "content": "Sure! I'll set up the service using pnpm and strict TypeScript as you prefer."},
]

result = svc.add(messages, user_id=user_id)
print("\nNew memories extracted:")
for item in result.get("results", []):
    print(f"  [{item['event']}] {item['memory']}")

svc.close()
