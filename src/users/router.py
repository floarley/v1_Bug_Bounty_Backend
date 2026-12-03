from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import create_access_token, hash_password, verify_password
from src.users.models import UserModel, UserRole
from src.users.schemas import (
    LoginAccount,
    ReadCurrentProfile,
    RegisterAccount,
    RegisterAccountResponse,
    TokenResponse,
)

router = APIRouter(
    prefix="/auth",
    tags=["Users"],
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterAccountResponse,
)
async def register_account(
    account_data: RegisterAccount,
    db: AsyncSession = Depends(get_db),
):
    query = select(UserModel).where(
        or_(
            UserModel.login == account_data.login,
            UserModel.email == account_data.email,
        )
    )
    result = await db.execute(query)
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Логин или почта уже используется.",
        )

    hashed_pswd = hash_password(account_data.password.get_secret_value())
    account = UserModel(
        login=account_data.login,
        email=account_data.email,
        hashed_password=hashed_pswd,
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=TokenResponse,
)
async def login_account(
    account_data: LoginAccount,
    db: AsyncSession = Depends(get_db),
):
    query = select(UserModel).where(UserModel.login == account_data.login)
    result = await db.execute(query)
    account = result.scalar_one_or_none()

    if account is None or not verify_password(
        account_data.password.get_secret_value(), account.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Логин или пароль неверный.",
        )

    token = create_access_token(account.id)
    return TokenResponse(access_token=token)


@router.get(
    "/profile/top",
    status_code=status.HTTP_200_OK,
    response_model=list[ReadCurrentProfile],
)
async def read_top_profiles(
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(UserModel)
        .where(UserModel.role == UserRole.HUNTER)
        .order_by(UserModel.rewards.desc(), UserModel.sent_bug_reports.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get(
    "/profile/{id}",
    status_code=status.HTTP_200_OK,
    response_model=ReadCurrentProfile,
)
async def read_profile(
    id: int,
    db: AsyncSession = Depends(get_db),
):
    query = select(UserModel).where(UserModel.id == id)
    result = await db.execute(query)
    account = result.scalar_one_or_none()
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Аккаунт не найден.",
        )
    return account