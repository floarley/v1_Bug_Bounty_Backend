from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from src.reports.models import BugReportStatus, SeverityReports


class BugReportSchema(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=25000)


class BugReportSchemaResponse(BaseModel):
    title: str
    description: str
    status: BugReportStatus
    severity: SeverityReports
    id: int
    user_id: int
    program_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReadMyselfBugReports(BaseModel):
    id: int
    title: str
    program_id: int
    user_id: int
    severity: SeverityReports
    status: BugReportStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TriageBugReport(BaseModel):
    severity: SeverityReports
    reward_amount: int = Field(ge=0, le=99999999)
    status: BugReportStatus


class TriageBugReportResponse(BaseModel):
    id: int
    severity: SeverityReports
    reward_amount: int
    status: BugReportStatus

    model_config = ConfigDict(from_attributes=True)


class CommentToBugReport(BaseModel):
    description: str = Field(min_length=1, max_length=25000)


class CommentToBugReportResponse(BaseModel):
    id: int
    user_id: int
    bug_report_id: int
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommentsBugReportList(BaseModel):
    id: int
    user_id: int
    bug_report_id: int
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)