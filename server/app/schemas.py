"""Request bodies for the implemented slice."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    email: str = Field(max_length=254)
    password: str = Field(max_length=128)
    remember: bool = False


class CreateQuestionInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: str = Field(max_length=200)
    body: str = Field(max_length=20000)
    tags: list[str] = Field(default_factory=list, max_length=10)


class VoteInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    value: int


class BookmarkInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    bookmarked: bool | None = None


class CreateAnswerInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    body: str = Field(max_length=20000)


class CreateCommentInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    body: str = Field(max_length=600)
