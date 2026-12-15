from contextlib import asynccontextmanager

from fastapi import FastAPI

from my_project.repositories import PetRepository, UserRepository
from my_project.router import router
from my_project.services import ArticleService, PetService, UserService


@asynccontextmanager
async def lifespan(app: FastAPI):
    from my_project.db import engine, init_db, session

    await init_db()
    app.state.session = session
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

user_repository = UserRepository()
pet_repository = PetRepository()

app.state.user_service = UserService(user_repository)
app.state.article_service = ArticleService(user_repository)
app.state.pet_service = PetService(pet_repository, user_repository)  

app.include_router(router)