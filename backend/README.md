# agent-long-term-memory

Long-term memory for LLM chat apps. Facts about the user are pulled from each
exchange, stored in a FAISS index on disk and recalled in later conversations.

This directory holds both the `agent_long_term_memory` package (`src/`) and
the FastAPI app built on it (`app/`, `main.py`). See the
[project README](https://github.com/devrahulbanjara/agent-long-term-memory#readme)
for how to run the app.

## Usage

```python
from agent_long_term_memory import MemoryChat, MemoryStore

memory = MemoryStore(embeddings, path="memory_store")
chat = MemoryChat(llm, memory)

reply = await chat.generate_response("My name is Rahul and I love table tennis")
await chat.flush()  # wait until the extracted facts are saved

memory.search("What sport do I play?")  # ['likes table tennis', ...]
```

`embeddings` is any LangChain `Embeddings` and `llm` any LangChain chat model
that supports structured output. See [`examples/quickstart.py`](examples/quickstart.py).

| Name | What it does |
| --- | --- |
| `MemoryStore(embeddings, path)` | `save(text)` and `search(query, k=3)` over a FAISS index saved to `path` |
| `MemoryChat(llm, memory, system_prompt=..., k=3)` | `generate_response(text)` replies using recalled facts and saves new ones in the background, `extract_and_save(user_msg, ai_msg)` does the extraction directly, `flush()` waits for pending saves |
| `ExtractedMemory` | The structured output schema used for extraction |

The index is stored with pickle, so only load directories this package wrote.
