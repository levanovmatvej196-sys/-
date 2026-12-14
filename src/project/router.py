from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from project.schemas import (
    ArticleCreate,
    ArticleResponse,
    PetCreate,
    PetResponse,
    StatusResponse,
    UserCreate,
    UserResponse,
)
from project.services import ArticleService, PetService, UserService
router = APIRouter()


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def get_pet_service(request: Request) -> PetService:
    return request.app.state.pet_service
def get_article_service(request: Request) -> ArticleService:
    return request.app.state.article_service

async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.session() as session:
        yield session


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
PetServiceDep = Annotated[PetService, Depends(get_pet_service)]
ArticleServiceDep = Annotated[ArticleService, Depends(get_article_service)]
DbSessionDep = Annotated[AsyncSession, Depends(get_db_session)]


@router.get("/status", response_model=StatusResponse)
def get_status() -> StatusResponse:
    return StatusResponse(status="ok")


@router.post("/signup", response_model=UserResponse)
async def signup(
    user: UserCreate, user_service: UserServiceDep, session: DbSessionDep
) -> UserResponse:
    created_user = await user_service.signup(user, session)
    return UserResponse(name=created_user.name, email=created_user.email)


@router.get("/users/{login}", response_model=UserResponse)
async def get_user(
    login: str, user_service: UserServiceDep, session: DbSessionDep
) -> UserResponse:
    user = await user_service.get_by_login(login, session)
    return UserResponse(name=user.name, email=user.email)


@router.get("/users", response_model=list[UserResponse])
async def get_all_users(
    user_service: UserServiceDep, session: DbSessionDep
) -> list[UserResponse]:
    users = await user_service.get_all(session)
    return [UserResponse(name=user.name, email=user.email) for user in users]
@router.post(
    "/users/{login}/pets/{pet_id}", response_model=PetResponse
)
async def add_pet_to_user(
    login: str,
    pet_id: int,
    pet_service: PetServiceDep,
    session: DbSessionDep,
) -> PetResponse:
    return await pet_service.add_pet_to_user(login, pet_id, session)


@router.get("/users/{login}/pets", response_model=list[PetResponse])
async def get_user_pets(
    login: str, pet_service: PetServiceDep, session: DbSessionDep
) -> list[PetResponse]:
    return await pet_service.get_user_pets(login, session)

@router.post(
    "/pets", status_code=status.HTTP_201_CREATED, response_model=PetResponse
)
async def create_pet(
    pet: PetCreate, pet_service: PetServiceDep, session: DbSessionDep
) -> PetResponse:
    return await pet_service.create(pet, session)


@router.get("/pets/filter", response_model=list[PetResponse])
async def filter_pets(
    species: str,
    pet_service: PetServiceDep,
    session: DbSessionDep,
) -> list[PetResponse]:
    return await pet_service.get_by_species(species, session)


@router.get("/pets/{pet_id}", response_model=PetResponse)
async def get_pet(
    pet_id: int, pet_service: PetServiceDep, session: DbSessionDep
) -> PetResponse:
    return await pet_service.get_by_id(pet_id, session)


@router.get("/pets", response_model=list[PetResponse])
async def get_all_pets(
    pet_service: PetServiceDep, session: DbSessionDep
) -> list[PetResponse]:
    return await pet_service.get_all(session)

@router.post(
    "/users/{user_id}/articles",
    status_code=status.HTTP_201_CREATED,
    response_model=ArticleResponse,
)
async def create_article(
    user_id: int,
    body: ArticleCreate,
    article_service: ArticleServiceDep,
    session: DbSessionDep,
) -> ArticleResponse:
    return await article_service.create(user_id, body, session)


@router.get("/users/{user_id}/articles", response_model=list[ArticleResponse])
async def get_user_articles(
    user_id: int, article_service: ArticleServiceDep, session: DbSessionDep
) -> list[ArticleResponse]:
    return await article_service.get_by_user(user_id, session)