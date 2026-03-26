from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import PrimaryKeyConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, relationship, mapped_column

from sdvor_agent_test_task.database import Base
import sdvor_agent_test_task.models as models


class Creators(Base):

    __tablename__ = "creators"

    id: Mapped[UUID] = mapped_column(
        index=True, primary_key=True, default=uuid4
    )
    name: Mapped[Optional[str]] = mapped_column(default=None)

    videos: Mapped["models.Videos"] = relationship(back_populates="creator")
