"""Long-term memory for LLM chat apps.

    from agent_long_term_memory import MemoryChat, MemoryStore

    memory = MemoryStore(embeddings, path="memory_store")
    chat = MemoryChat(llm, memory)
    reply = await chat.generate_response("My name is Rahul")
    await chat.flush()  # wait until "name is Rahul" is saved

`embeddings` is any LangChain `Embeddings` and `llm` any LangChain chat
model that supports structured output.
"""

from importlib.metadata import PackageNotFoundError, version

from agent_long_term_memory.chat import MemoryChat
from agent_long_term_memory.prompts import (
    DEFAULT_SYSTEM_PROMPT,
    MEMORY_EXTRACTION_PROMPT,
)
from agent_long_term_memory.schemas import ExtractedMemory
from agent_long_term_memory.store import MemoryStore

try:
    __version__ = version("agent-long-term-memory")
except PackageNotFoundError:  # running from a source checkout
    __version__ = "0.0.0"

__all__ = [
    "DEFAULT_SYSTEM_PROMPT",
    "MEMORY_EXTRACTION_PROMPT",
    "ExtractedMemory",
    "MemoryChat",
    "MemoryStore",
    "__version__",
]
