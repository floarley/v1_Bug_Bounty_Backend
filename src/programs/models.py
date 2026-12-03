from datetime import datetime
import enum
from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base


class ProgramStatus(str, enum.Enum):
    MODERATION = "moderation"
    ACTIVE = "active"
    PAUSED = "paused"


class VendorProgram(Base):
    __tablename__ = "vendor_programs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(nullable=False, unique=True)
    image_url: Mapped[str | None] = mapped_column(nullable=True)
    got_reports: Mapped[int] = mapped_column(default=0)
    min_reward: Mapped[int] = mapped_column(nullable=False)
    max_reward: Mapped[int] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ProgramStatus] = mapped_column(default=ProgramStatus.MODERATION)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())