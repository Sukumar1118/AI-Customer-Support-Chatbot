from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from .routes.chat import router
from .services.llm_service import client


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    try:
        yield
    finally:
        await client.close()


app = FastAPI(lifespan=lifespan)
app.include_router(router, prefix="/api")
