from typing import Annotated
from fastapi import Query
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from my_project.models import Article
from my_project.schemas import (
    ArticleCreate,
    ArticleResponse,
    PetCreate,
    PetResponse,
    StatusResponse,
    UserCreate,
    UserResponse,
)
from my_project.services import ArticleService, PetService, UserService

router = APIRouter()


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def get_article_service(request: Request) -> ArticleService:
    return request.app.state.article_service


def get_pet_service(request: Request) -> PetService:
    return request.app.state.pet_service


type UserServiceDep = Annotated[UserService, Depends(get_user_service)]
type ArticleServiceDep = Annotated[ArticleService, Depends(get_article_service)]
type PetServiceDep = Annotated[PetService, Depends(get_pet_service)]


async def get_session(request: Request):
    session: async_sessionmaker[AsyncSession] = request.app.state.session
    async with session.begin() as sess:
        yield sess


type SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/status")
def get_status() -> StatusResponse:
    return StatusResponse(status="ok")


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreate, user_service: UserServiceDep, session: SessionDep):
    await user_service.signup(user, session)


# Новый эндпоинт: все пользователи
@router.get("/users", response_model=list[UserResponse])
async def get_all_users(user_service: UserServiceDep, session: SessionDep):
    users = await user_service.get_all(session)
    return [UserResponse(name=u.name, email=u.email) for u in users]


@router.get("/users/{id}", response_model=UserResponse)
async def get_user_by_id(
    id: int, user_service: UserServiceDep, session: SessionDep
) -> UserResponse:
    user = await user_service.get_by_id(id, session)
    return UserResponse(name=user.name, email=user.email)


@router.post("/users/{user_id}/articles", status_code=status.HTTP_201_CREATED)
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
        ArticleResponse(id=a.id, title=a.title, content=a.content)
        for a in articles
    ]


# --- Pets ---

@router.post("/signup_pet", response_model=PetResponse, status_code=status.HTTP_201_CREATED)
async def signup_pet(
    body: PetCreate,
    service: PetServiceDep,
    session: SessionDep,
) -> PetResponse:
    pet = await service.create(body, session)
    return PetResponse(id=pet.id, name=pet.name, species=pet.species)


@router.get("/pet/{name}", response_model=PetResponse)
async def get_pet(
    name: str,
    service: PetServiceDep,
    session: SessionDep,
) -> PetResponse:
    pet = await service.get_by_name(name, session)
    return PetResponse(id=pet.id, name=pet.name, species=pet.species)


@router.get("/all_pets", response_model=list[PetResponse])
async def get_all_pets(
    service: PetServiceDep,
    session: SessionDep,
) -> list[PetResponse]:
    pets = await service.get_all(session)
    return [PetResponse(id=p.id, name=p.name, species=p.species, owner_id=p.owner_id) for p in pets]


@router.get("/pets/filter", response_model=list[PetResponse])
async def filter_pets(
    service: PetServiceDep,
    session: SessionDep,
    species: str = Query(..., description="Вид/порода питомца"),
) -> list[PetResponse]:
    pets = await service.filter_by_species(species, session)
    return [
        PetResponse(id=p.id, name=p.name, species=p.species, owner_id=p.owner_id)
        for p in pets
    ]   