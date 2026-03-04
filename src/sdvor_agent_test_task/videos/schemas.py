from uuid import UUID
import datetime as dt
from typing import Optional, Annotated, Self, ClassVar

from pydantic import BaseModel, Field, ConfigDict, model_validator


class Video(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    views_count: Annotated[Optional[int], Field(default=0)]
    video_created_at: Annotated[Optional[dt.datetime], Field(default=None)]
    likes_count: Annotated[Optional[int], Field(default=0)]
    reports_count: Annotated[Optional[int], Field(default=0)]
    comments_count: Annotated[Optional[int], Field(default=0)]
    creator_id: Annotated[Optional[UUID], Field(default=None)] 
    created_at: Annotated[Optional[dt.datetime], Field(default=None)]
    updated_at: Annotated[Optional[dt.datetime], Field(default=None)]


class VideoWithId(Video):
    id: UUID


class VideoSnapshot(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    video_id: Annotated[Optional[UUID], Field(default=None)] 
    views_count: Annotated[Optional[int], Field(default=0)]
    likes_count: Annotated[Optional[int], Field(default=0)]
    reports_count: Annotated[Optional[int], Field(default=0)]
    comments_count: Annotated[Optional[int], Field(default=0)]
    delta_views_count: Annotated[Optional[int], Field(default=0)]
    delta_likes_count: Annotated[Optional[int], Field(default=0)]
    delta_reports_count: Annotated[Optional[int], Field(default=0)]
    delta_comments_count: Annotated[Optional[int], Field(default=0)]
    created_at: Annotated[Optional[dt.datetime], Field(default=None)]
    updated_at: Annotated[Optional[dt.datetime], Field(default=None)]


class VideoSnapshotWithId(VideoSnapshot):
    id: UUID


class VideoSnapshotWitoutVideoId(VideoSnapshot):
    video_id: ClassVar[UUID]


class GetVideosResponse(BaseModel):
    videos: Optional[list[VideoWithId]] = None


class PostCreateVideos(BaseModel):
    videos: list[Video]

    @model_validator(mode="after")
    def assert_creator_id_in_all_videos(self) -> Self:
        if any(filter(lambda video: video.creator_id is None, self.videos)):
            raise ValueError("creator_id not provided")
        return self


class PostCreateVideosResponse(BaseModel):
    videos: Optional[list[VideoWithId]] = None


class PatchChangeVideo(BaseModel):
    video_params: Video


class PatchChangeVideoResponse(BaseModel):
    video: VideoWithId


class DeleteVideos(BaseModel):
    videos_ids: list[UUID]


class GetVideoSnapshotsResopnse(BaseModel):
    video_snapshots: Optional[list[VideoSnapshotWithId]] = None


class PostCreateVideoSnapshot(BaseModel):
    video_snapshots: list[VideoSnapshotWitoutVideoId]

    
class PostCreateVideoSnapshotResponse(BaseModel):
    video_snapshots: Optional[list[VideoSnapshotWithId]] = None


class PatchChangeVideoSnapshot(BaseModel):
    video_snapshot_params: VideoSnapshotWitoutVideoId


class PatchChangeVideoSnapshotResponse(BaseModel):
    video_snapshot: Optional[VideoSnapshotWithId] = None 


class DeleteVideosSnapshots(BaseModel):
    videos_snapshots_ids: list[UUID]
