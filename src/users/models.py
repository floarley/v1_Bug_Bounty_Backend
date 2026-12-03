from datetime import datetime
import enum
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base


class UserRole(str, enum.Enum):
    HUNTER = "hunter"
    TRIAGER = "triager"
    VENDOR = "vendor"
    SUPPORT = "support"
    ARBITR = "arbitr"
    ADMIN = "admin"


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    role: Mapped[UserRole] = mapped_column(default=UserRole.HUNTER)
    sent_bug_reports: Mapped[int] = mapped_column(default=0)
    rewards: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())