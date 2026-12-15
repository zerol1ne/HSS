from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from my_project.models import Article
from my_project.schemas import (
    ArticleCreate,
    ArticleResponse,
    StatusResponse,
    UserCreate,
    UserResponse,
)
from my_project.services import ArticleService, UserService

router = APIRouter()

@router.post('/signup_pet', status_code = 201)
def petssign(pets: Pets):
    global pets_database
    if pets.name in pets_database:
        raise HTTPException(status.HTTP_306_RESERVED)
    pets_database[pets.name] = pets



@router.get('/pet/{name}')
def get_pets(name:str) -> PetsResponse:
    if name  not in pets_database:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    pets = pets_database[name]
    return PetsResponse(       
                        name = pets.name,
                        id = pets.id

@router.get('/all_pets', response_model=list[str])
def get_all_pets():
    return [pet.id for pet in pets_database.values()]
    
def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def get_article_service(request: Request) -> ArticleService:
    return request.app.state.article_service


type UserServiceDep = Annotated[UserService, Depends(get_user_service)]
type ArticleServiceDep = Annotated[ArticleService, Depends(get_article_service)]


async def get_session(request: Request):
    session: async_sessionmaker[AsyncSession] = request.app.state.session
    async with session.begin() as sess:
        yield sess


type SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/status")
def get_status() -> StatusResponse:
    return StatusResponse(status="ok")


@router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
)
async def signup(user: UserCreate, user_service: UserServiceDep, session: SessionDep):
    await user_service.signup(user, session)


@router.get("/users/{id}")
async def get_user_by_id(
    id: int, user_service: UserServiceDep, session: SessionDep
) -> UserResponse:
    user = await user_service.get_by_id(id, session)
    return UserResponse(
        name=user.name,
        email=user.email,
    )


@router.post(
    "/users/{user_id}/articles",
    status_code=status.HTTP_201_CREATED,
)
async def create_article(
    user_id: int,
    body: ArticleCreate,
    service: ArticleServiceDep,
    session: SessionDep,
):
    await service.create(user_id, body, session)


@router.get("/users/{user_id}/articles")
async def get_all_articles(
    user_id: int, user_service: UserServiceDep, session: SessionDep
) -> list[ArticleResponse]:
    user = await user_service.get_by_id(user_id, session)
    articles: list[Article] = await user.awaitable_attrs.articles
    return [
        ArticleResponse(
            id=a.id,
            title=a.title,
            content=a.content,
        )
        for a in articles
    ]
