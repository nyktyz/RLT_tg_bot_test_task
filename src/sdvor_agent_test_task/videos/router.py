from typing import Annotated
from uuid import UUID

from pydantic import ValidationError

from fastapi import APIRouter, Depends, status
from fastapi.exceptions import HTTPException

# from sqlalchemy.dialects.postgresql import insert as upsert
from sqlalchemy.orm import Session 
from sqlalchemy import select, insert, update, delete

from sdvor_agent_test_task.database import get_db_session
import sdvor_agent_test_task.videos.schemas as videos_schemas
import sdvor_agent_test_task.videos.models as videos_models

router = APIRouter(prefix="/videos", tags=["videos"])


@router.get("/")
async def get_videos(
    session: Annotated[Session, Depends(get_db_session)]
) -> videos_schemas.GetVideosResponse: 
    results = []
    try:
        db_result = session.scalars(select(videos_models.Videos)).all()
        for row in db_result:
           results.append(videos_schemas.VideoWithId.model_validate(row))
        return videos_schemas.GetVideosResponse(videos=results)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.post("/create")
async def create_video(
    data: videos_schemas.PostCreateVideos,
    session: Annotated[Session, Depends(get_db_session)]
) -> videos_schemas.PostCreateVideosResponse:
    videos = []
    try:
        videos_to_create = [video.model_dump(exclude_none=True) for video in data.videos]
        db_result = session.scalars(
            insert(videos_models.Videos)
            .returning(videos_models.Videos),
            videos_to_create
        ).all()
        for row in db_result:
            row = {column.name: getattr(row, column.name) for column in row.__table__.columns}
            videos.append(videos_schemas.VideoWithId.model_validate(row))
        return videos_schemas.PostCreateVideosResponse(videos=videos)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.patch("/{video_id}/change")
async def change_video(
    video_id: UUID,
    data: videos_schemas.PatchChangeVideo,
    session: Annotated[Session, Depends(get_db_session)]
) -> videos_schemas.PatchChangeVideoResponse:
    video_params = data.model_dump(exclude_none=True).get("video_params")
    assert video_params
    video_params["id"] = video_id
    try:
        session.execute(
            update(videos_models.Videos),
            [video_params],
        )
        updated_video = session.get(videos_models.Videos, video_id)
        assert updated_video
        return videos_schemas.PatchChangeVideoResponse(
            video=videos_schemas.VideoWithId.model_validate(
                {
                    column.name: getattr(updated_video, column.name) 
                    for column in updated_video.__table__.columns
                }
            )
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.delete("/delete")
async def delete_videos(
    data: videos_schemas.DeleteVideos,
    session: Annotated[Session, Depends(get_db_session)]
) -> None: 

    try:
        session.execute(
            delete(videos_models.Videos)
            .where(videos_models.Videos.id.in_(data.videos_ids))
        )
        return

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.get("/{video_id}/video-snapshots")
async def get_video_snapshots(
    video_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> videos_schemas.GetVideoSnapshotsResopnse:
    # TODO отрывков видео слишком много, swagger.ui не может все отрендерить -> добавить пагинацию
    # UPD рендеринг возможен в случае, если отключить подсветку синтаксиса в swagger.ui,
    # но это временное решение
    results = []
    try:
        db_result = session.scalars(
            select(videos_models.VideoSnapshots)
            .where(videos_models.Videos.id == video_id)
        ).all()
        for row in db_result:
            row = {column.name: getattr(row, column.name) for column in row.__table__.columns}
            results.append(videos_schemas.VideoSnapshotWithId.model_validate(row))
        return videos_schemas.GetVideoSnapshotsResopnse(video_snapshots=results)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.post("/{video_id}/video-snapshots/create")
async def create_video_snapshots(
    video_id: UUID,
    data: videos_schemas.PostCreateVideoSnapshot, 
    session: Annotated[Session, Depends(get_db_session)],
) -> videos_schemas.PostCreateVideoSnapshotResponse: 
    video_snapshots = []
    try:
        video_snapshots_to_create = [video_snapshot.model_dump(exclude_none=True) for video_snapshot in data.video_snapshots]
        for video_snapshot in video_snapshots_to_create:
            video_snapshot["video_id"] = video_id
        db_result = session.scalars(
            insert(videos_models.VideoSnapshots)
            .returning(videos_models.VideoSnapshots),
            video_snapshots_to_create
        ).all()
        for row in db_result:
            row = {column.name: getattr(row, column.name) for column in row.__table__.columns}
            video_snapshots.append(videos_schemas.VideoSnapshotWithId.model_validate(row))
        return videos_schemas.PostCreateVideoSnapshotResponse(video_snapshots=video_snapshots)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.patch("/{video_id}/video-snapshots/{video_snapshot_id}/change")
async def change_video_snapshots(
    video_id: UUID,
    video_snapshot_id: UUID,
    data: videos_schemas.PatchChangeVideoSnapshot,
    session: Annotated[Session, Depends(get_db_session)]
) -> videos_schemas.PatchChangeVideoSnapshotResponse: 
    video_snapshot_params = data.model_dump(exclude_none=True).get("video_snapshot_params")
    assert video_snapshot_params
    video_snapshot_params["id"] = video_snapshot_id
    video_snapshot_params["video_id"] = video_id
    try:
        session.execute(
            update(videos_models.VideoSnapshots),
            [video_snapshot_params],
        )
        updated_video_snapshot = session.get(videos_models.VideoSnapshots, video_snapshot_id)
        assert updated_video_snapshot
        return videos_schemas.PatchChangeVideoSnapshotResponse(
            video_snapshot=videos_schemas.VideoSnapshotWithId.model_validate(
                {
                    column.name: getattr(updated_video_snapshot, column.name) 
                    for column in updated_video_snapshot.__table__.columns
                }
            )
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )


@router.delete("/{video_id}/video-snapshots/delete")
async def delete_video_snapshots(
    video_id: UUID,
    data: videos_schemas.DeleteVideosSnapshots,
    session: Annotated[Session, Depends(get_db_session)]
) -> None: 
    try:
        session.execute(
            delete(videos_models.VideoSnapshots)
            .where(
                (videos_models.VideoSnapshots.id.in_(data.videos_snapshots_ids)) &
                (videos_models.VideoSnapshots.video_id == video_id)
            )

        )
        return

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc)
        )
    