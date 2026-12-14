from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from project.models import Pet, User

class DuplicateUserError(Exception):
    def __init__(self, field: str) -> None:
        self.field = field
        super().__init__(f"User {field} already exists")


class DuplicatePetError(Exception):
    pass


class UserRepository:
    async def save(self, user: User, session: AsyncSession) -> User:
        user.login = user.login.strip().casefold()
        user.email = user.email.strip().casefold()
        session.add(user)
        try:
            await session.commit()
        except IntegrityError as error:
            await session.rollback()
            message = str(error.orig)
            if "users.login" in message or "uq_users_login" in message:
                raise DuplicateUserError("login") from error
            if "users.email" in message or "uq_users_email" in message:
                raise DuplicateUserError("email") from error
            raise
        await session.refresh(user)
        return user

    async def get_by_id(self, user_id: int, session: AsyncSession) -> User | None:
        return await session.get(User, user_id)

    async def get_by_login(self, login: str, session: AsyncSession) -> User | None:
        query = select(User).where(User.login == login.strip().casefold())
        return await session.scalar(query)

    async def has_users(self, session: AsyncSession) -> bool:
        query = select(User.id).limit(1)
        return await session.scalar(query) is not None

    async def get_all(self, session: AsyncSession) -> list[User]:
        query = select(User).order_by(User.id)
        result = await session.scalars(query)
        return list(result.all())


class PetRepository:
    async def save(self, pet: Pet, session: AsyncSession) -> Pet:
        if await session.get(Pet, pet.id) is not None:
            raise DuplicatePetError(f"Pet {pet.id} already exists")
        session.add(pet)
        try:
            await session.commit()
        except IntegrityError as error:
            await session.rollback()
            if "pets.id" in str(error.orig):
                raise DuplicatePetError(f"Pet {pet.id} already exists") from error
            raise
        await session.refresh(pet)
        return pet

    async def get_by_id(self, pet_id: int, session: AsyncSession) -> Pet | None:
        return await session.get(Pet, pet_id)

    async def get_all(self, session: AsyncSession) -> list[Pet]:
        query = select(Pet).order_by(Pet.id)
        result = await session.scalars(query)
        return list(result.all())

    async def get_by_species(
        self, species: str, session: AsyncSession
    ) -> list[Pet]:
        query = (
            select(Pet)
            .where(func.lower(Pet.species) == species.strip().casefold())
            .order_by(Pet.id)
        )
        result = await session.scalars(query)
        return list(result.all())
     async def get_by_owner(
        self, owner_id: int, session: AsyncSession
    ) -> list[Pet]:
        query = select(Pet).where(Pet.owner_id == owner_id).order_by(Pet.id)
        result = await session.scalars(query)
        return list(result.all())

    async def set_owner(
        self, pet: Pet, owner_id: int, session: AsyncSession
    ) -> Pet:
        pet.owner_id = owner_id
        await session.commit()
        await session.refresh(pet)
        return pet