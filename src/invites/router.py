from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.invites.models import InviteStatus, ProgramInvite
from src.invites.schemas import (
    InviteDecision,
    InviteProgram,
    InviteProgramResponse,
    InvitesList,
)
from src.programs.models import VendorProgram
from src.users.models import UserModel, UserRole

router = APIRouter(tags=["Invites"])


@router.post(
    "/programs/{program_id}/invites",
    response_model=InviteProgramResponse,
    status_code=status.HTTP_201_CREATED,
)
async def send_invite_program(
    program_id: int,
    invite_data: InviteProgram,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.VENDOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав.")
    query = select(VendorProgram).where(
        VendorProgram.id == program_id, VendorProgram.user_id == current_user.id
    )
    result = await db.execute(query)
    program = result.scalar_one_or_none()
    if program is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Программа не найдена или принадлежит не вам.",
        )
    query_triager = select(UserModel).where(UserModel.login == invite_data.login)
    result_triager = await db.execute(query_triager)
    triager = result_triager.scalar_one_or_none()
    if triager is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Триажер не найден.")
    if triager.role != UserRole.TRIAGER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь не является триажером.",
        )
    existing_query = select(ProgramInvite).where(
        ProgramInvite.program_id == program_id, ProgramInvite.triager_id == triager.id
    )
    result = await db.execute(existing_query)
    existing_invite = result.scalar_one_or_none()
    if existing_invite is not None:
        if existing_invite.status == InviteStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Приглашение уже отправлено.",
            )
        if existing_invite.status == InviteStatus.ACCEPTED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Пользователь уже находится в команде триажа.",
            )
        existing_invite.status = InviteStatus.PENDING
        await db.commit()
        await db.refresh(existing_invite)
        return existing_invite
    invite = ProgramInvite(program_id=program_id, triager_id=triager.id)
    db.add(invite)
    await db.commit()
    await db.refresh(invite)
    return invite


@router.patch(
    "/invites/{id}",
    status_code=status.HTTP_200_OK,
    response_model=InviteProgramResponse,
)
async def answer_invite(
    id: int,
    invite_answer_data: InviteDecision,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.TRIAGER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав.")
    query = select(ProgramInvite).where(
        ProgramInvite.id == id, ProgramInvite.triager_id == current_user.id
    )
    result = await db.execute(query)
    invite = result.scalar_one_or_none()
    if invite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Приглашение не найдено или было отправлено не вам.",
        )
    if invite.status != InviteStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже ответили на это приглашение.",
        )
    invite.status = invite_answer_data.status
    await db.commit()
    await db.refresh(invite)
    return invite


@router.get(
    "/invites",
    status_code=status.HTTP_200_OK,
    response_model=list[InvitesList],
)
async def read_pending_invites(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.TRIAGER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав.")
    query = select(ProgramInvite).where(
        ProgramInvite.status == InviteStatus.PENDING,
        ProgramInvite.triager_id == current_user.id,
    )
    result = await db.execute(query)
    invites = result.scalars().all()
    return invites