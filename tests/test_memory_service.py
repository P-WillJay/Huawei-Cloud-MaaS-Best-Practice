"""Tests for MemoryService."""
import sys
sys.path.insert(0, ".")

import pytest
from unittest.mock import MagicMock, patch
from src.memory_service import MemoryService


@pytest.fixture
def mock_memory():
    with patch("src.memory_service.Memory") as MockMemory:
        instance = MagicMock()
        MockMemory.from_config.return_value = instance
        svc = MemoryService()
        yield svc, instance


def test_add(mock_memory):
    svc, m = mock_memory
    m.add.return_value = {"results": [{"id": "1", "memory": "likes TS", "event": "ADD"}]}
    result = svc.add("I like TypeScript", user_id="u1")
    m.add.assert_called_once()
    assert result["results"][0]["event"] == "ADD"


def test_search(mock_memory):
    svc, m = mock_memory
    m.search.return_value = {"results": [{"id": "1", "memory": "likes TS", "score": 0.9}]}
    result = svc.search("TypeScript", user_id="u1")
    m.search.assert_called_once_with("TypeScript", top_k=10, filters={"user_id": "u1"}, threshold=0.1)
    assert result["results"][0]["score"] == 0.9


def test_get_all(mock_memory):
    svc, m = mock_memory
    m.get_all.return_value = {"results": [{"id": "1", "memory": "likes TS"}]}
    result = svc.get_all(user_id="u1")
    m.get_all.assert_called_once_with(filters={"user_id": "u1"})
    assert len(result["results"]) == 1


def test_update(mock_memory):
    svc, m = mock_memory
    m.update.return_value = {"message": "Memory updated successfully!"}
    result = svc.update("mem1", "likes strict TS")
    m.update.assert_called_once_with("mem1", "likes strict TS", metadata=None)


def test_delete(mock_memory):
    svc, m = mock_memory
    m.delete.return_value = {"message": "Memory deleted successfully!"}
    result = svc.delete("mem1")
    m.delete.assert_called_once_with("mem1")


def test_history(mock_memory):
    svc, m = mock_memory
    m.history.return_value = [{"id": "mem1", "old_memory": "likes JS", "new_memory": "likes TS"}]
    result = svc.history("mem1")
    m.history.assert_called_once_with("mem1")
    assert len(result) == 1
