"""Test mem0 memory lifecycle: add → search → update → search again → history → delete → verify."""
import sys
sys.path.insert(0, ".")

from src.memory_service import MemoryService

svc = MemoryService()
USER = "jay"

def sep(title):
    print(f"\n{'='*20} {title} {'='*20}")


# ── 1. Add memories ──
sep("1. ADD — 写入初始记忆")
messages = [
    {"role": "user", "content": "I use Python 3.11 for all my projects."},
    {"role": "user", "content": "I prefer dark mode in VS Code."},
    {"role": "user", "content": "My team uses GitLab for CI/CD."},
]
result = svc.add(messages, user_id=USER)
memories_after_add = {}
for item in result.get("results", []):
    print(f"  [{item['event']}] id={item['id']}  → {item['memory']}")
    memories_after_add[item["memory"]] = item["id"]


# ── 2. Get all ──
sep("2. GET_ALL — 查看全部记忆")
all_mem = svc.get_all(user_id=USER)
for m in all_mem.get("results", []):
    print(f"  id={m['id']}  → {m['memory']}")
    memories_after_add[m["memory"]] = m["id"]


# ── 3. Search ──
sep("3. SEARCH — 语义检索")
query = "What IDE setting does the user prefer?"
found = svc.search(query, user_id=USER, top_k=3)
print(f"  Query: {query}")
for r in found.get("results", []):
    print(f"  [{r['score']:.2f}] id={r['id']}  → {r['memory']}")


# ── 4. Update ──
sep("4. UPDATE — 修改记忆（偏好变更）")
# Find the Python version memory to update
python_mem_id = None
for mem_text, mem_id in memories_after_add.items():
    if "Python" in mem_text:
        python_mem_id = mem_id
        break

if python_mem_id:
    print(f"  Before: {memories_after_add}")
    update_result = svc.update(python_mem_id, "User uses Python 3.13 for all projects")
    print(f"  Update result: {update_result}")

    # Verify update via search
    verify = svc.search("Python version", user_id=USER, top_k=3)
    print("  After update, search results:")
    for r in verify.get("results", []):
        print(f"    [{r['score']:.2f}] {r['memory']}")
else:
    print("  (skipped — no Python memory found)")


# ── 5. History ──
sep("5. HISTORY — 查看记忆变更历史")
if python_mem_id:
    history = svc.history(python_mem_id)
    print(f"  History for memory {python_mem_id}:")
    for h in history:
        print(f"    {h}")
else:
    # Try with any memory
    any_id = list(memories_after_add.values())[0] if memories_after_add else None
    if any_id:
        history = svc.history(any_id)
        print(f"  History for memory {any_id}:")
        for h in history:
            print(f"    {h}")


# ── 6. Add conflicting memory (dedup test) ──
sep("6. DEDUP — 添加冲突记忆，观察 mem0 如何合并/更新")
conflict_msgs = [
    {"role": "user", "content": "Actually I switched to light mode in VS Code."},
]
result2 = svc.add(conflict_msgs, user_id=USER)
for item in result2.get("results", []):
    print(f"  [{item['event']}] id={item.get('id','?')}  → {item.get('memory','')}")

# Check if old dark mode was updated
after_dedup = svc.get_all(user_id=USER)
print("  All memories after dedup:")
for m in after_dedup.get("results", []):
    print(f"    id={m['id']}  → {m['memory']}")


# ── 7. Delete ──
sep("7. DELETE — 删除单条记忆")
# Delete the GitLab memory
gitlab_mem_id = None
for mem_text, mem_id in memories_after_add.items():
    if "GitLab" in mem_text or "CI" in mem_text:
        gitlab_mem_id = mem_id
        break

if not gitlab_mem_id:
    # Try from current all_mem
    for m in after_dedup.get("results", []):
        if "GitLab" in m["memory"] or "CI" in m["memory"]:
            gitlab_mem_id = m["id"]
            break

if gitlab_mem_id:
    del_result = svc.delete(gitlab_mem_id)
    print(f"  Deleted {gitlab_mem_id}: {del_result}")
else:
    # Just delete the first one
    all_now = svc.get_all(user_id=USER)
    if all_now.get("results"):
        first_id = all_now["results"][0]["id"]
        del_result = svc.delete(first_id)
        print(f"  Deleted {first_id}: {del_result}")
        gitlab_mem_id = first_id

# Verify deletion
remaining = svc.get_all(user_id=USER)
print(f"  Remaining memories: {len(remaining.get('results', []))}")
for m in remaining.get("results", []):
    print(f"    id={m['id']}  → {m['memory']}")


# ── 8. Search after delete ──
sep("8. SEARCH AFTER DELETE — 确认已删除的记忆搜不到")
if gitlab_mem_id:
    check = svc.search("CI/CD platform", user_id=USER, top_k=5)
    print(f"  Query: CI/CD platform")
    for r in check.get("results", []):
        print(f"    [{r['score']:.2f}] {r['memory']}")
    if not check.get("results"):
        print("    (no results — correctly deleted)")


svc.close()
print("\nLifecycle test complete.")
