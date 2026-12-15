from sqlalchemy import exists, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from my_project.models import Pet, User


class UserRepository:
    def __init__(self): ...

    async def save(self, user: User, session: AsyncSession):
        session.add(user)
        await session.commit()

    async def exists_by_id(self, id: int, session: AsyncSession) -> bool:
        q = select(exists().where(User.id == id))
        s = await session.execute(q)
        return bool(s.scalar_one())

    async def get_by_id(self, id: int, session: AsyncSession) -> User | None:
        return await session.get(User, id)

    async def get_all(self, session: AsyncSession) -> list[User]:
        q = select(User).order_by(User.id)
        s = await session.execute(q)
        return list(s.scalars().all())

    async def exists_by_login_or_email(
        self, login: str, email: str, session: AsyncSession
    ) -> tuple[bool, bool]:
        """Один запрос вместо двух. Возвращает (login_exists, email_exists)."""
        q = select(User).where(or_(User.login == login, User.email == email))
        s = await session.execute(q)
        found = list(s.scalars().all())
        return (
            any(u.login == login for u in found),
            any(u.email == email for u in found),
        )


class PetRepository:
    def __init__(self): ...

    async def save(self, pet: Pet, session: AsyncSession):
        session.add(pet)
        await session.commit()

    async def get_by_id(self, id: int, session: AsyncSession) -> Pet | None:
        return await session.get(Pet, id)

    async def get_by_name(self, name: str, session: AsyncSession) -> Pet | None:
        q = select(Pet).where(Pet.name == name)
        s = await session.execute(q)
        return s.scalar_one_or_none()

    async def get_all(self, session: AsyncSession) -> list[Pet]:
        q = select(Pet).order_by(Pet.id)
        s = await session.execute(q)
        return list(s.scalars().all())

    async def filter_by_species(
        self, species: str, session: AsyncSession
    ) -> list[Pet]:
        q = select(Pet).where(Pet.species == species).order_by(Pet.id)
        s = await session.execute(q)
        return list(s.scalars().all())

