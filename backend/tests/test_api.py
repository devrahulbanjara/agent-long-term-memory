import pytest
from fastapi.testclient import TestClient

from agent_long_term_memory import MemoryChat, MemoryStore
from app.core.dependencies import get_llm_service
from main import app
from tests.fakes import fake_embeddings, fake_llm


@pytest.fixture
def client(tmp_path):
    chat = MemoryChat(
        fake_llm("Nice to meet you, Rahul!"),
        MemoryStore(fake_embeddings(), tmp_path / "store"),
    )
    app.dependency_overrides[get_llm_service] = lambda: chat
    # Not used as a context manager, so the lifespan (which loads the real
    # models) does not run.
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_chat_returns_the_reply(client):
    response = client.post("/chat", json={"message": "My name is Rahul"})

    assert response.status_code == 200
    assert response.json() == {"message": "Nice to meet you, Rahul!"}


def test_chat_rejects_a_missing_message(client):
    response = client.post("/chat", json={})

    assert response.status_code == 422


def test_chat_errors_become_500(tmp_path):
    class BrokenChat:
        async def generate_response(self, message):
            raise RuntimeError("model is down")

    app.dependency_overrides[get_llm_service] = lambda: BrokenChat()
    try:
        response = TestClient(app).post("/chat", json={"message": "hi"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal Server Error"}
