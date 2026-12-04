from functools import lru_cache

from agent_long_term_memory import MemoryChat, MemoryStore

from app.core.config import get_settings


@lru_cache
def get_llm_service() -> MemoryChat:
    # Imported here so that importing the app does not load torch and the
    # embedding model; they are loaded once, at startup (see main.py).
    from langchain_groq import ChatGroq
    from langchain_huggingface.embeddings import HuggingFaceEmbeddings

    settings = get_settings()
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2"
    )
    memory = MemoryStore(embeddings=embeddings, path="memory_store")
    llm = ChatGroq(
        model="llama-3.1-8b-instant", api_key=settings.GROQ_API_KEY, temperature=0.7
    )
    return MemoryChat(llm=llm, memory=memory)
