from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class RegisterAccount(BaseModel):
    login: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=255)


class RegisterAccountResponse(BaseModel):
    id: int
    login: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class LoginAccount(BaseModel):
    login: str = Field(min_length=1, max_length=255)
    password: SecretStr = Field(min_length=1, max_length=255)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ReadCurrentProfile(BaseModel):
    id: int
    login: str
    sent_bug_reports: int
    rewards: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)