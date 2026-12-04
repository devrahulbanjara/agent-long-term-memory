"""Offline stand-ins for the chat model and embeddings."""

from typing import Any

from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.runnables import RunnableLambda
from pydantic import Field

from agent_long_term_memory import ExtractedMemory


def fake_embeddings() -> DeterministicFakeEmbedding:
    return DeterministicFakeEmbedding(size=32)


class FakeChatModel(FakeMessagesListChatModel):
    """Replies from a fixed list and extracts a fixed list of facts.

    Every prompt it receives is recorded in `prompts`.
    """

    facts: list[str] = Field(default_factory=list)
    fail_extraction: bool = False
    prompts: list[list[BaseMessage]] = Field(default_factory=list)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs: Any):
        self.prompts.append(list(messages))
        return super()._generate(messages, stop, run_manager, **kwargs)

    def with_structured_output(self, schema, **kwargs: Any):
        assert schema is ExtractedMemory

        def extract(_messages) -> ExtractedMemory:
            if self.fail_extraction:
                raise RuntimeError("extraction failed")
            return ExtractedMemory(facts=self.facts)

        return RunnableLambda(extract)


def fake_llm(*replies: str, facts: list[str] | None = None, **kwargs: Any):
    return FakeChatModel(
        responses=[AIMessage(content=reply) for reply in replies],
        facts=facts or [],
        **kwargs,
    )
