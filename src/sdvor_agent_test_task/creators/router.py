from uuid import UUID, uuid4
from typing import Annotated

from sqlalchemy.orm import Session
from sqlalchemy.orm import exc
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
            detail=str(exc)
        )
        

@router.get("/get_creator_by_id/{creator_id}")
async def get_creator_by_id(
    creator_id: UUID,
    session: Annotated[Session, Depends(get_db_session)]
) -> creators_schemas.CreatorWithId:
    try:
        creator: creators_models.Creators = session.scalar(
            select(creators_models.Creators)
            .where(creators_models.Creators.id == creator_id)
        )

        if creator is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Creator with id {creator_id} not found"
            )

        return creators_schemas.CreatorWithId(
            id=creator.id, name=creator.name
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.post("/create")
async def create_creators(
    data: creators_schemas.PostCreateCreators,
    session: Annotated[Session, Depends(get_db_session)]
) -> creators_schemas.PostCreateCreatorsResponse:
    creators = []
    try:
        for creator_data in data.creators:
            creator = creators_models.Creators(
                id=uuid4(),
                name=creator_data.name
            )
            session.add(creator)
            creators.append(creator)

        session.commit()

        result_creators = []
        for creator in creators:
            result_creators.append(
                creators_schemas.CreatorWithId.model_validate(
                    {
                        column.name: getattr(creator, column.name)
                        for column in creator.__table__.columns
                    }
                )
            )

        return creators_schemas.PostCreateCreatorsResponse(creators=result_creators)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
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
        existing_creator = session.scalar(
            select(creators_models.Creators)
            .where(creators_models.Creators.id == creator_id)
        )

        if existing_creator is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Creator with id {creator_id} not found"
            )

        session.execute(
            update(creators_models.Creators),
            [creator_params],
        )
        updated_creator = session.get(creators_models.Creators, creator_id)
        assert updated_creator
        session.commit()

        return creators_schemas.PatchChangeCreatorResponse(
            creator=creators_schemas.CreatorWithId.model_validate(
                {
                    column.name: getattr(updated_creator, column.name)
                    for column in updated_creator.__table__.columns
                }
            )
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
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
        session.commit()
        return

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )
