from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from my_project.models import Article, User, UserRole
from my_project.repositories import UserRepository
from my_project.schemas import ArticleCreate, UserCreate


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession) -> User:
        all_users = await self.__user_repository.get_all(session)

        if len(all_users) == 0:
            role = UserRole.ADMIN
        else:
            role = UserRole.USER

        model = User(
            # id=0,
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
        user_exists = await self.__user_repository.exists_by_id(user_id, session)
        if not user_exists:
            raise HTTPException(status.HTTP_404_NOT_FOUND)

        model = Article(
            title=body.title,
            content=body.content,
            author_id=user_id,
        )
        session.add(model)
        await session.commit()

        return model

    async def get_by_user(self, user_id: int, session: AsyncSession): ...
