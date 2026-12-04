import logging
import threading
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings

logger = logging.getLogger(__name__)

# Older versions seeded every new index with this placeholder text, so stores
# created by them still contain it. It is never returned from a search.
_LEGACY_PLACEHOLDER = "Initial memory"


class MemoryStore:
    """Facts about the user, kept in a FAISS index that is saved to disk.

    Works with any LangChain `Embeddings`. The index is loaded from `path`
    if it exists and written back there after every save.

    The index is stored with pickle, so only point `path` at a directory
    that this store created.
    """

    def __init__(self, embeddings: Embeddings, path: str | Path = "memory_store"):
        self.embeddings = embeddings
        self.path = Path(path)
        self._lock = threading.Lock()
        self._db: FAISS | None = self._load()

    def _load(self) -> FAISS | None:
        if not self.path.exists():
            return None
        return FAISS.load_local(
            str(self.path), self.embeddings, allow_dangerous_deserialization=True
        )

    def save(self, text: str) -> None:
        """Embed `text`, add it to the index and persist the index."""
        text = text.strip()
        if not text:
            return
        # FAISS is not safe to modify from several threads at once.
        with self._lock:
            if self._db is None:
                self._db = FAISS.from_texts([text], self.embeddings)
            else:
                self._db.add_texts([text])
            self._db.save_local(str(self.path))
        logger.info("Memory stored: %s", text)

    def search(self, query: str, k: int = 3) -> list[str]:
        """Return up to `k` stored facts most similar to `query`."""
        with self._lock:
            if self._db is None:
                return []
            # one extra in case the legacy placeholder is among the results
            docs = self._db.similarity_search(query, k=k + 1)
        facts = [doc.page_content for doc in docs]
        return [fact for fact in facts if fact != _LEGACY_PLACEHOLDER][:k]
