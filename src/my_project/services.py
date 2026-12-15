from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from my_project.models import Article, Pet, User, UserRole
from my_project.repositories import PetRepository, UserRepository
from my_project.schemas import ArticleCreate, PetCreate, UserCreate


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession) -> User:
        login_exists, email_exists = await self.__user_repository.exists_by_login_or_email(
            user.login, user.email, session
        )
        if login_exists:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail="Login already taken",
            )
        if email_exists:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        all_users = await self.__user_repository.get_all(session)
        role = UserRole.ADMIN if len(all_users) == 0 else UserRole.USER

        model = User(
            login=user.login,
            name=user.name,
            role=role,
            email=user.email,
            password=user.password,
        )
        await self.__user_repository.save(model, session)
        return model

    async def get_by_id(self, id: int, session: AsyncSession) -> User:
        model = await self.__user_repository.get_by_id(id, session)
        if model is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                detail="User was not found",
            )
        return model

    async def get_all(self, session: AsyncSession) -> list[User]:
        return await self.__user_repository.get_all(session)


class ArticleService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def create(
        self,
        user_id: int,
        body: ArticleCreate,
        session: AsyncSession,
    ):
        if not await self.__user_repository.exists_by_id(user_id, session):
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User was not found")

        model = Article(
            title=body.title,
            content=body.content,
            author_id=user_id,
        )
        session.add(model)
        await session.commit()
        return model


class PetService:
    def __init__(self, pet_repository: PetRepository, user_repository: UserRepository):
        self.__pet_repository = pet_repository
        self.__user_repository = user_repository

    async def create(self, body: PetCreate, session: AsyncSession) -> Pet:
        existing = await self.__pet_repository.get_by_name(body.name, session)
        if existing is not None:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail="Pet with this name already exists",
            )

        if body.owner_id is not None:
            if not await self.__user_repository.exists_by_id(body.owner_id, session):
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    detail="Owner was not found",
                )

        model = Pet(name=body.name, species=body.species, owner_id=body.owner_id)
        await self.__pet_repository.save(model, session)
        return model

    async def get_by_name(self, name: str, session: AsyncSession) -> Pet:
        pet = await self.__pet_repository.get_by_name(name, session)
        if pet is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                detail="Pet was not found",
            )
        return pet

    async def get_all(self, session: AsyncSession) -> list[Pet]:
        return await self.__pet_repository.get_all(session)

    async def filter_by_species(
        self, species: str, session: AsyncSession
    ) -> list[Pet]:
        return await self.__pet_repository.filter_by_species(species, session)