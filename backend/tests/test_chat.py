import pytest

from agent_long_term_memory import MemoryChat, MemoryStore
from tests.fakes import fake_embeddings, fake_llm


@pytest.fixture
def store(tmp_path):
    return MemoryStore(fake_embeddings(), tmp_path / "store")


async def test_reply_is_returned_and_kept_in_history(store):
    chat = MemoryChat(fake_llm("Nice to meet you!"), store)

    reply = await chat.generate_response("Hi")
    await chat.flush()

    assert reply == "Nice to meet you!"
    assert [m.type for m in chat.history] == ["system", "human", "ai"]
    assert chat.history[-1].content == "Nice to meet you!"


async def test_extracted_facts_are_saved(store):
    chat = MemoryChat(
        fake_llm("Hello Rahul", facts=["name is Rahul", "  ", "likes tea "]), store
    )

    await chat.generate_response("I'm Rahul and I like tea")
    await chat.flush()

    assert sorted(store.search("name is Rahul", k=5)) == ["likes tea", "name is Rahul"]


async def test_recalled_facts_are_added_to_the_prompt(store):
    store.save("likes table tennis")
    llm = fake_llm("Play table tennis!")
    chat = MemoryChat(llm, store)

    await chat.generate_response("likes table tennis")
    await chat.flush()

    first_message = llm.prompts[0][0]
    assert first_message.type == "system"
    assert "What you know about the user" in first_message.content
    assert "likes table tennis" in first_message.content


async def test_no_memory_message_when_nothing_is_recalled(store):
    llm = fake_llm("Hi")
    chat = MemoryChat(llm, store, system_prompt="Be brief.")

    await chat.generate_response("Hello")

    assert [m.content for m in llm.prompts[0]] == ["Be brief.", "Hello"]


async def test_failed_extraction_does_not_break_the_chat(store):
    chat = MemoryChat(fake_llm("Hi", "Still here", fail_extraction=True), store)

    assert await chat.generate_response("Hello") == "Hi"
    await chat.flush()
    assert await chat.generate_response("Again") == "Still here"

    assert store.search("Hello") == []


async def test_extract_and_save_returns_the_saved_facts(store):
    chat = MemoryChat(fake_llm(facts=["allergic to nuts"]), store)

    assert await chat.extract_and_save("I'm allergic to nuts", "Noted") == [
        "allergic to nuts"
    ]


async def test_flush_waits_for_every_pending_save(store):
    chat = MemoryChat(fake_llm("a", "b", facts=["likes tea"]), store)

    await chat.generate_response("one")
    await chat.generate_response("two")
    await chat.flush()

    assert not chat._background_tasks
    assert store.search("likes tea", k=5) == ["likes tea", "likes tea"]
