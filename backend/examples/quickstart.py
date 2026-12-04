"""Teach the assistant a fact, then ask about it in a fresh session.

Run from the backend directory with GROQ_API_KEY set (or in .env):

    uv run python examples/quickstart.py
"""

import asyncio
import os
import tempfile

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface.embeddings import HuggingFaceEmbeddings

from agent_long_term_memory import MemoryChat, MemoryStore


async def main() -> None:
    load_dotenv()
    llm = ChatGroq(model="llama-3.1-8b-instant", api_key=os.environ["GROQ_API_KEY"])
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2"
    )

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "memory_store")

        first = MemoryChat(llm, MemoryStore(embeddings, path))
        print(await first.generate_response("Hi! I'm Rahul and I love table tennis."))
        await first.flush()

        # A new session with no chat history, only what was saved to disk.
        second = MemoryChat(llm, MemoryStore(embeddings, path))
        print(await second.generate_response("What sport should I play this weekend?"))
        await second.flush()


if __name__ == "__main__":
    asyncio.run(main())
