import asyncio
import logging

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from agent_long_term_memory.prompts import (
    DEFAULT_SYSTEM_PROMPT,
    MEMORY_EXTRACTION_PROMPT,
)
from agent_long_term_memory.schemas import ExtractedMemory
from agent_long_term_memory.store import MemoryStore

logger = logging.getLogger(__name__)


class MemoryChat:
    """A chat session that recalls stored facts and learns new ones.

    Each reply is generated with the most relevant stored facts added to the
    prompt. After replying, facts worth keeping are extracted from the
    exchange in the background and saved to the store. Call `flush()` to
    wait for that, for example before a script exits.
    """

    def __init__(
        self,
        llm: BaseChatModel,
        memory: MemoryStore,
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
        k: int = 3,
    ):
        self.llm = llm
        self.memory = memory
        self.k = k
        self.history: list[BaseMessage] = [SystemMessage(content=system_prompt)]
        # asyncio only keeps weak references to tasks, so hold on to them
        # until they finish or they can be garbage collected mid-run.
        self._background_tasks: set[asyncio.Task] = set()

    async def generate_response(self, user_input: str) -> str:
        # Embedding and FAISS calls are blocking, so keep them off the loop.
        relevant_memories = await asyncio.to_thread(
            self.memory.search, user_input, self.k
        )

        # Prepare conversation with context
        current_prompt: list[BaseMessage] = []
        if relevant_memories:
            context_str = "What you know about the user:\n" + "\n".join(
                f"• {m}" for m in relevant_memories
            )
            current_prompt.append(SystemMessage(content=context_str))

        current_prompt.extend([*self.history, HumanMessage(content=user_input)])

        response = await self.llm.ainvoke(current_prompt)
        content = response.text

        self.history.append(HumanMessage(content=user_input))
        self.history.append(AIMessage(content=content))

        task = asyncio.create_task(self.extract_and_save(user_input, content))
        self._background_tasks.add(task)
        task.add_done_callback(self._background_tasks.discard)

        return content

    async def extract_and_save(self, user_msg: str, ai_msg: str) -> list[str]:
        """Extract facts about the user from one exchange and store them.

        Returns the facts that were saved. Failures are logged, not raised,
        so a bad extraction never breaks the chat.
        """
        try:
            extraction_prompt = MEMORY_EXTRACTION_PROMPT.format(
                user_msg=user_msg, ai_msg=ai_msg
            )
            structured_llm = self.llm.with_structured_output(ExtractedMemory)
            result = await structured_llm.ainvoke(
                [HumanMessage(content=extraction_prompt)]
            )

            saved = []
            for fact in result.facts:
                fact = fact.strip()
                if fact:
                    await asyncio.to_thread(self.memory.save, fact)
                    saved.append(fact)
            return saved
        except Exception:
            logger.exception("Memory extraction failed")
            return []

    async def flush(self) -> None:
        """Wait for memories from earlier replies to be saved."""
        while self._background_tasks:
            await asyncio.gather(*self._background_tasks)
