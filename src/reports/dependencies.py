from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.invites.models import InviteStatus, ProgramInvite
from src.programs.models import VendorProgram
from src.users.models import UserModel, UserRole


async def verify_program_reports_access(
    program_id: int,
    current_user: UserModel,
    db: AsyncSession,
) -> VendorProgram:
    query = select(VendorProgram).where(VendorProgram.id == program_id)
    program = (await db.execute(query)).scalar_one_or_none()
    if program is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Программа не найдена.",
        )

    if current_user.role in (UserRole.ADMIN, UserRole.ARBITR):
        return program

    if current_user.role == UserRole.VENDOR and program.user_id == current_user.id:
        return program

    if current_user.role == UserRole.TRIAGER:
        invite_query = select(ProgramInvite).where(
            ProgramInvite.program_id == program_id,
            ProgramInvite.triager_id == current_user.id,
            ProgramInvite.status == InviteStatus.ACCEPTED,
        )
        result = await db.execute(invite_query)
        invite = result.scalar_one_or_none()
        if invite is not None:
            return program

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="У вас нет доступа к отчётам этой программы.",
    )