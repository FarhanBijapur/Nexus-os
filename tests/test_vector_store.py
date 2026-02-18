import pytest

from memory.vector_store import VectorMemory, FAISS_AVAILABLE, EMBEDDING_AVAILABLE


def test_store_and_retrieve_and_clear(tmp_path, monkeypatch):
    # ensure we use a fresh directory for persistence by overriding paths
    vm = VectorMemory()

    # clear any existing data
    vm.clear()
    assert len(vm) == 0

    # storing empty or non-string should be ignored
    vm.store("")
    vm.store(None)  # type: ignore
    assert len(vm) == 0

    vm.store("hello world")
    assert len(vm) == 1
    results = vm.retrieve("hello")
    assert "hello world" in results

    # retrieving when there is nothing should return empty list
    vm.clear()
    assert vm.retrieve("anything") == []


def test_retrieve_substring_when_no_vectors(monkeypatch):
    # simulate environment with no faiss/embeddings by monkeypatching flags
    monkeypatch.setattr("memory.vector_store.FAISS_AVAILABLE", False)
    monkeypatch.setattr("memory.vector_store.EMBEDDING_AVAILABLE", False)
    vm = VectorMemory()
    vm.clear()
    vm.store("foo bar baz")
    assert vm.retrieve("bar") == ["foo bar baz"]


@pytest.mark.skipif(not FAISS_AVAILABLE or not EMBEDDING_AVAILABLE,
                    reason="vector functionality not available")
def test_vector_indexing():
    # only run this if the dependencies are installed
    vm = VectorMemory()
    vm.clear()
    vm.store("a test")
    # index should have exactly one element
    assert vm.count == 1
    assert vm.retrieve("test") == ["a test"]
