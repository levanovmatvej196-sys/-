from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class StatusResponse(BaseModel):
    status: str


class UserResponse(BaseModel):
    name: str
    email: str


class PetCreate(BaseModel):
    id: int
    name: str
    species: str
    age: int


class PetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    species: str
    age: int
    owner_id: int | None = None

class UserCreate(BaseModel):
    login: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
    name: Annotated[str, StringConstraints(min_length=6, max_length=20)]
    email: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
    password: Annotated[str, StringConstraints(min_length=6, max_length=32)]

class ArticleCreate(BaseModel):
    title: str
    content: str


class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str