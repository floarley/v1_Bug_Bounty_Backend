from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.invites.models import InviteStatus


class InviteProgram(BaseModel):
    login: str = Field(min_length=1, max_length=255)


class InviteProgramResponse(BaseModel):
    id: int
    program_id: int
    triager_id: int
    status: InviteStatus
    invited_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InvitesList(BaseModel):
    id: int
    program_id: int
    triager_id: int
    status: InviteStatus
    invited_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InviteDecision(BaseModel):
    status: InviteStatus

    @field_validator("status")
    @classmethod
    def check_decision_status(cls, value: InviteStatus) -> InviteStatus:
        if value not in (InviteStatus.ACCEPTED, InviteStatus.DECLINED):
            raise ValueError("Можно выбрать только accepted или declined.")
        return value