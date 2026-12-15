from contextlib import asynccontextmanager

from fastapi import FastAPI

from my_project.repositories import UserRepository
from my_project.router import router
from my_project.services import ArticleService, UserService


@asynccontextmanager
async def lifespan(app: FastAPI):
    from my_project.db import engine, init_db, session

    # Инициализация (запуск приложения)
    await init_db()

    app.state.session = session

    yield
    # Освождение ресурсов (остановка приложения)
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

user_repository = UserRepository()
app.state.user_service = UserService(user_repository)
app.state.article_service = ArticleService(user_repository)

app.include_router(router)
