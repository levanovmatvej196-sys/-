from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from project.models import Article, Pet, User, UserRole
from project.repositories import (
    DuplicatePetError,
    DuplicateUserError,
    PetRepository,
    UserRepository,
)
from project.schemas import ArticleCreate, PetCreate, UserCreate


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession) -> User:
        role = (
            UserRole.ADMIN
            if not await self.__user_repository.has_users(session)
            else UserRole.USER
        )
        model = User(
            login=user.login,
            name=user.name,
            email=user.email,
            password=user.password,
            role=role,
        )
        try:
            return await self.__user_repository.save(model, session)
        except DuplicateUserError as error:
            label = "логином" if error.field == "login" else "почтой"
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Пользователь с таким {label} уже существует",
            ) from error

    async def get_by_id(self, user_id: int, session: AsyncSession) -> User:
        user = await self.__user_repository.get_by_id(user_id, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        return user

    async def get_by_login(self, login: str, session: AsyncSession) -> User:
        user = await self.__user_repository.get_by_login(login, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        return user

    async def get_all(self, session: AsyncSession) -> list[User]:
        return await self.__user_repository.get_all(session)


class PetService:
     def __init__(
        self, pet_repository: PetRepository, user_repository: UserRepository
    ) -> None:
        self.__pet_repository = pet_repository
        self.__user_repository = user_repository
     async def create(self, pet: PetCreate, session: AsyncSession) -> Pet:
        model = Pet(**pet.model_dump())
        try:
            return await self.__pet_repository.save(model, session)
        except DuplicatePetError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Животное с таким id уже существует",
            ) from error

     async def get_by_id(self, pet_id: int, session: AsyncSession) -> Pet:
        pet = await self.__pet_repository.get_by_id(pet_id, session)
        if pet is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Животное не найдено",
            )
        return pet

     async def get_all(self, session: AsyncSession) -> list[Pet]:
        return await self.__pet_repository.get_all(session)

     async def get_by_species(
        self, species: str, session: AsyncSession
    ) -> list[Pet]:
        return await self.__pet_repository.get_by_species(species, session)
        async def add_pet_to_user(
        self, login: str, pet_id: int, session: AsyncSession
    ) -> Pet:
            user = await self.__user_repository.get_by_login(login, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        pet = await self.get_by_id(pet_id, session)
        if pet.owner_id is not None and pet.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="У животного уже есть владелец",
            )
        return await self.__pet_repository.set_owner(pet, user.id, session)

     async def get_user_pets(
        self, login: str, session: AsyncSession
    ) -> list[Pet]:
        user = await self.__user_repository.get_by_login(login, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        return await self.__pet_repository.get_by_owner(user.id, session)
class ArticleService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.__user_repository = user_repository

    async def create(
        self, user_id: int, body: ArticleCreate, session: AsyncSession
    ) -> Article:
        user = await self.__user_repository.get_by_id(user_id, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        model = Article(
            title=body.title,
            content=body.content,
            author_id=user_id,
        )
        session.add(model)
        await session.commit()
        await session.refresh(model)
        return model

    async def get_by_user(
        self, user_id: int, session: AsyncSession
    ) -> list[Article]:
        user = await self.__user_repository.get_by_id(user_id, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        query = (
            select(Article)
            .where(Article.author_id == user_id)
            .order_by(Article.id)
        )
        result = await session.scalars(query)
        return list(result.all())