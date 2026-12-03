from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from src.programs.models import ProgramStatus


class Program(BaseModel):
    image_url: str | None = None
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=25000)
    min_reward: int = Field(ge=10, le=99999999)
    max_reward: int = Field(ge=10, le=99999999)


class ProgramResponse(BaseModel):
    id: int
    title: str
    status: ProgramStatus
    min_reward: int
    max_reward: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReadPrograms(BaseModel):
    id: int
    title: str
    image_url: str | None
    min_reward: int
    max_reward: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReadProgram(BaseModel):
    id: int
    title: str
    image_url: str | None
    description: str
    min_reward: int
    max_reward: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)