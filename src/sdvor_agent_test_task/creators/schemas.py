from uuid import UUID
from typing import Annotated, Optional

from pydantic import BaseModel, Field


class Creator(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]


class CreatorWithId(Creator):
    id: Annotated[UUID, Field(...)]


class GetCreatorsResponse(BaseModel):
    creators: list[CreatorWithId] = []


class PostCreateCreators(BaseModel):
    creators: list[Creator]


class PostCreateCreatorsResponse(BaseModel):
    creators: list[CreatorWithId] = []


class PatchChangeCreator(BaseModel):
    creator_params: Creator


class PatchChangeCreatorResponse(BaseModel):
    creator: CreatorWithId


class DeleteCreators(BaseModel):
    creators_ids: list[UUID]
