from uuid import UUID
from typing import Annotated

from sqlalchemy.orm import Session
from sqlalchemy import select, insert, update, delete
from fastapi import APIRouter, Depends, HTTPException, status

from sdvor_agent_test_task.database import get_db_session
import sdvor_agent_test_task.creators.models as creators_models
import sdvor_agent_test_task.creators.schemas as creators_schemas


router = APIRouter(prefix="/creators", tags=["creators"])


@router.get("/")
async def get_creators(
    session: Annotated[Session, Depends(get_db_session)]
) -> creators_schemas.GetCreatorsResponse:
    results = []
    try:
        db_result = session.scalars(select(creators_models.Creators)).all()
        for row in db_result:
            row = {column.name: getattr(row, column.name) for column in row.__table__.columns}
            results.append(creators_schemas.CreatorWithId.model_validate(row))
        return creators_schemas.GetCreatorsResponse(creators=results)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc
        )
        

@router.post("/create")
async def create_creators(
    data: creators_schemas.PostCreateCreators,
    session: Annotated[Session, Depends(get_db_session)]
) -> creators_schemas.PostCreateCreatorsResponse:
    creators = []
    try:
        creators_to_create = [creator.model_dump(exclude_none=True) for creator in data.creators]
        db_result = session.scalars(
            insert(creators_models.Creators)
            .returning(creators_models.Creators),
            creators_to_create
        ).all()
        for row in db_result:
            row = {column.name: getattr(row, column.name) for column in row.__table__.columns}
            creators.append(creators_schemas.CreatorWithId.model_validate(row))
        return creators_schemas.PostCreateCreatorsResponse(creators=creators)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc
        )


@router.patch("/{creator_id}/change")
async def change_creator(
    creator_id: UUID,
    data: creators_schemas.PatchChangeCreator,
    session: Annotated[Session, Depends(get_db_session)]
) -> creators_schemas.PatchChangeCreatorResponse:
    creator_params = data.model_dump(exclude_none=True).get("creator_params")
    assert creator_params
    creator_params["id"] = creator_id
    try:
        session.execute(
            update(creators_models.Creators),
            [creator_params],
        )
        updated_creator = session.get(creators_models.Creators, creator_id)
        assert updated_creator
        return creators_schemas.PatchChangeCreatorResponse(
            creator=creators_schemas.CreatorWithId.model_validate(
                {
                    column.name: getattr(updated_creator, column.name)
                    for column in updated_creator.__table__.columns
                }
            )
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc
        )


@router.delete("/delete")
async def delete_creators(
    data: creators_schemas.DeleteCreators,
    session: Annotated[Session, Depends(get_db_session)]

):
    try:
        session.execute(
            delete(creators_models.Creators)
            .where(creators_models.Creators.id.in_(data.creators_ids))
        )
        return

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc
        )
