from langchain_community.vectorstores import FAISS

from agent_long_term_memory import MemoryStore
from tests.fakes import fake_embeddings


def test_search_on_empty_store_returns_nothing(tmp_path):
    store = MemoryStore(fake_embeddings(), tmp_path / "store")

    assert store.search("anything") == []
    assert not (tmp_path / "store").exists()


def test_saved_fact_can_be_found(tmp_path):
    store = MemoryStore(fake_embeddings(), tmp_path / "store")

    store.save("likes table tennis")

    assert store.search("likes table tennis") == ["likes table tennis"]


def test_search_returns_at_most_k(tmp_path):
    store = MemoryStore(fake_embeddings(), tmp_path / "store")
    for fact in [
        "name is Rahul",
        "likes tea",
        "lives in Kathmandu",
        "allergic to nuts",
    ]:
        store.save(fact)

    assert len(store.search("tea", k=2)) == 2
    # the exact match ranks first with deterministic embeddings
    assert store.search("likes tea", k=1) == ["likes tea"]


def test_blank_text_is_ignored(tmp_path):
    store = MemoryStore(fake_embeddings(), tmp_path / "store")

    store.save("   ")

    assert store.search("anything") == []


def test_facts_persist_across_instances(tmp_path):
    path = tmp_path / "store"
    MemoryStore(fake_embeddings(), path).save("name is Rahul")

    reloaded = MemoryStore(fake_embeddings(), path)

    assert reloaded.search("name is Rahul") == ["name is Rahul"]


def test_legacy_placeholder_is_never_returned(tmp_path):
    # Stores written by earlier versions start with this placeholder.
    path = tmp_path / "store"
    FAISS.from_texts(["Initial memory", "likes tea"], fake_embeddings()).save_local(
        str(path)
    )

    store = MemoryStore(fake_embeddings(), path)

    assert store.search("Initial memory", k=1) == ["likes tea"]
