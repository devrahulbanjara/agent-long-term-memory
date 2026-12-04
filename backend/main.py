from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core import get_llm_service
from app.routes import chat_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the models at startup instead of on the first request.
    chat = get_llm_service()
    yield
    # Let memories from the last replies finish saving before exiting.
    await chat.flush()


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/chat", tags=["chat"])
