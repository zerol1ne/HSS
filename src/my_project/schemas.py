from typing import Annotated

from pydantic import BaseModel, EmailStr, StringConstraints


class StatusResponse(BaseModel):
    status: str


class UserCreate(BaseModel):
    login: Annotated[str, StringConstraints(min_length=1)]
    name: Annotated[str, StringConstraints(min_length=1)]
    email: EmailStr
    password: Annotated[str, StringConstraints(min_length=6, max_length=32)]


class UserResponse(BaseModel):
    name: str
    email: str


class ArticleCreate(BaseModel):
    title: str
    content: str


class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str


class PetCreate(BaseModel):
    name: str
    species: str


class PetResponse(BaseModel):
    id: int
    name: str
    species: str