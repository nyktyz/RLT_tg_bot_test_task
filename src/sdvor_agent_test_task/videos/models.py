from uuid import UUID, uuid4
import datetime as dt

from sqlalchemy import ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sdvor_agent_test_task.database import Base
import sdvor_agent_test_task.models as models


class Videos(Base):

    __tablename__ = "videos"

    id: Mapped[UUID] = mapped_column(
        index=True, primary_key=True, default=uuid4
    )
    views_count: Mapped[int] = mapped_column()
    video_created_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.now)
    likes_count: Mapped[int] = mapped_column()
    reports_count: Mapped[int] = mapped_column()
    comments_count: Mapped[int] = mapped_column()
    creator_id: Mapped[UUID] = mapped_column(
        ForeignKey("creators.id"), index=True
    )
    created_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.now)
    updated_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.now)

    video_snapshots: Mapped[list["VideoSnapshots"]] = relationship(back_populates="video")
    creator: Mapped["models.Creators"] = relationship(back_populates="videos")



class VideoSnapshots(Base):
    __tablename__ = "video_snapshots"
    
    id: Mapped[UUID] = mapped_column(
        index=True, primary_key=True, default=uuid4
    )
    video_id: Mapped[UUID] = mapped_column(
        ForeignKey("videos.id"), index=True
    )
    views_count: Mapped[int] = mapped_column()
    likes_count: Mapped[int] = mapped_column()
    reports_count: Mapped[int] = mapped_column()
    comments_count: Mapped[int] = mapped_column()
    delta_views_count: Mapped[int] = mapped_column()
    delta_likes_count: Mapped[int] = mapped_column()
    delta_reports_count: Mapped[int] = mapped_column()
    delta_comments_count: Mapped[int] = mapped_column()
    created_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.now)
    updated_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.now)

    video: Mapped["Videos"] = relationship(back_populates="video_snapshots")

