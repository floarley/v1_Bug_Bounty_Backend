from datetime import datetime
import enum
from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base


class SeverityReports(str, enum.Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BugReportStatus(str, enum.Enum):
    CREATED = "created"
    DECLINED = "declined"
    TRIAGING = "triaging"
    IN_WORK_VENDOR = "in_work_vendor"
    INFORMATIVE = "informative"
    ACCEPTED = "accepted"
    DUPLICATE = "duplicate"
    NEED_INFO = "need_info"
    APPEAL = "appeal"


class BugReport(Base):
    __tablename__ = "bug_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    program_id: Mapped[int] = mapped_column(
        ForeignKey("vendor_programs.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[SeverityReports] = mapped_column(default=SeverityReports.NONE)
    comments_count: Mapped[int] = mapped_column(default=0)
    reward_amount: Mapped[int] = mapped_column(default=0)
    status: Mapped[BugReportStatus] = mapped_column(default=BugReportStatus.CREATED)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class CommentBugReport(Base):
    __tablename__ = "comments_to_bug_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    bug_report_id: Mapped[int