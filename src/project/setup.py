from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from project.repositories import PetRepository, UserRepository
from project.router import router
from project.services import ArticleService, PetService, UserService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    from project.db import engine, init_db, session

    try:
        await init_db()
        app.state.session = session
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.state.user_service = UserService(UserRepository())
app.state.pet_service = PetService(PetRepository(), UserRepository())
app.state.article_service = ArticleService(UserRepository())
app.include_router(router)
