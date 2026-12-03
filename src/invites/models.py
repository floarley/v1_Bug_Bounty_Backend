from datetime import datetime
import enum
from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base


class InviteStatus(str, enum.Enum):
    PENDING = "pending"
    DECLINED = "declined"
    ACCEPTED = "accepted"


class ProgramInvite(Base):
    __tablename__ = "program_triagers"

    id: Mapped[int] = mapped_column(primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("vendor_programs.id", ondelete="CASCADE"))
    triager_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[InviteStatus] = mapped_column(default=InviteStatus.PENDING)
    invited_at: Mapped[datetime] = mapped_column(server_default=func.now())

    __table_args__ = (
        UniqueConstraint("program_id", "triager_id", name="uq_program_triager"),
    )