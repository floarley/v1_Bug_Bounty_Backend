from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.programs.models import ProgramStatus, VendorProgram
from src.programs.schemas import Program, ProgramResponse, ReadProgram, ReadPrograms
from src.users.models import UserModel, UserRole


router = APIRouter(tags=["Programs"])


@router.post(
    "/programs",
    status_code=status.HTTP_201_CREATED,
    response_model=ProgramResponse,
)
async def create_program(
    program_data: Program,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.VENDOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав.")
    if program_data.min_reward > program_data.max_reward:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Минимальная награда не может быть больше максимальной.",
        )
    query = select(VendorProgram).where(VendorProgram.title == program_data.title)
    result = await db.execute(query)
    existed_program = result.scalar_one_or_none()
    if existed_program is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Программа с таким названием уже существует.",
        )
    program = VendorProgram(**program_data.model_dump(), user_id=current_user.id)
    db.add(program)
    await db.commit()
    await db.refresh(program)
    return program


@router.patch(
    "/programs/{id}/verify",
    status_code=status.HTTP_200_OK,
    response_model=ProgramResponse,
)
async def verify_program(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role not in (UserRole.SUPPORT, UserRole.ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав.")
    query = select(VendorProgram).where(VendorProgram.id == id)
    result = await db.execute(query)
    program = result.scalar_one_or_none()
    if program is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Программа не найдена.")
    program.status = ProgramStatus.ACTIVE
    await db.commit()
    await db.refresh(program)
    return program


@router.get(
    "/programs",
    status_code=status.HTTP_200_OK,
    response_model=list[ReadPrograms],
)
async def read_programs(
    page: int = Query(default=1, ge=1, description="Номер страницы."),
    size: int = Query(default=10, ge=1, le=100, description="Количество программ на страницу"),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * size
    query = (
        select(VendorProgram)
        .where(VendorProgram.status == ProgramStatus.ACTIVE)
        .order_by(VendorProgram.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    result = await db.execute(query)
    programs = result.scalars().all()
    return programs


@router.get(
    "/programs/{id}",
    status_code=status.HTTP_200_OK,
    response_model=ReadProgram,
)
async def read_current_program(
    id: int,
    db: AsyncSession = Depends(get_db),
):
    query = select(VendorProgram).where(VendorProgram.id == id)
    result = await db.execute(query)
    program = result.scalar_one_or_none()
    if program is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Программа не найдена.")
    if program.status != ProgramStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Программа неактивна.")
    return program