from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.programs.models import ProgramStatus, VendorProgram
from src.reports.dependencies import verify_program_reports_access
from src.reports.models import BugReport, BugReportStatus, CommentBugReport
from src.reports.schemas import (
    BugReportSchema,
    BugReportSchemaResponse,
    CommentsBugReportList,
    CommentToBugReport,
    CommentToBugReportResponse,
    ReadMyselfBugReports,
    TriageBugReport,
    TriageBugReportResponse,
)
from src.users.models import UserModel, UserRole

router = APIRouter(tags=["Reports"])


@router.post(
    "/programs/{id}/bug-report",
    status_code=status.HTTP_201_CREATED,
    response_model=BugReportSchemaResponse,
)
async def create_bug_report(
    id: int,
    bug_report_data: BugReportSchema,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.HUNTER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Отправка отчётов доступна только хантерам.",
        )
    query = select(VendorProgram).where(VendorProgram.id == id)
    result = await db.execute(query)
    program = result.scalar_one_or_none()
    if program is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Программа не найдена.",
        )
    if program.status != ProgramStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Программа неактивна.",
        )
    bug_report = BugReport(
        **bug_report_data.model_dump(), user_id=current_user.id, program_id=id
    )
    program.got_reports += 1
    current_user.sent_bug_reports += 1
    db.add(bug_report)
    await db.commit()
    await db.refresh(bug_report)
    return bug_report


@router.get(
    "/programs/{program_id}/bug-reports",
    status_code=status.HTTP_200_OK,
    response_model=list[ReadMyselfBugReports],
)
async def read_reports_program(
    program_id: int,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    await verify_program_reports_access(program_id, current_user, db)
    offset = (page - 1) * size
    query = (
        select(BugReport)
        .where(BugReport.program_id == program_id)
        .order_by(BugReport.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.get(
    "/bug-reports/my",
    status_code=status.HTTP_200_OK,
    response_model=list[ReadMyselfBugReports],
)
async def read_my_bug_reports(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != UserRole.HUNTER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Этот раздел доступен только хантерам.",
        )
    query = (
        select(BugReport)
        .where(BugReport.user_id == current_user.id)
        .order_by(BugReport.created_at.desc())
    )
    result = await db.execute(query)
    bug_reports = result.scalars().all()
    return bug_reports


@router.get(
    "/bug-reports/{id}",
    status_code=status.HTTP_200_OK,
    response_model=BugReportSchemaResponse,
)
async def read_current_bug_report(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    query = select(BugReport).where(BugReport.id == id)
    result = await db.execute(query)
    bug_report = result.scalar_one_or_none()
    if bug_report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Баг отчёт не найден.",
        )
    if bug_report.user_id == current_user.id:
        return bug_report
    await verify_program_reports_access(bug_report.program_id, current_user, db)
    return bug_report


@router.patch(
    "/bug-reports/{report_id}/triage",
    status_code=status.HTTP_200_OK,
    response_model=TriageBugReportResponse,
)
async def triage_bug_report(
    report_id: int,
    triage_data: TriageBugReport,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role == UserRole.ARBITR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Арбитр рассматривает отчёты только в статусе апелляции.",
        )

    if triage_data.status in (BugReportStatus.CREATED, BugReportStatus.APPEAL):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недопустимый статус для триажа.",
        )

    query = select(BugReport).where(BugReport.id == report_id)
    result = await db.execute(query)
    bug_report = result.scalar_one_or_none()
    if bug_report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Баг отчёт не найден.",
        )

    if bug_report.status == BugReportStatus.APPEAL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Отчёт находится на рассмотрении у арбитра.",
        )

    program = await verify_program_reports_access(
        bug_report.program_id, current_user, db
    )

    hunter_query = select(UserModel).where(UserModel.id == bug_report.user_id)
    hunter = (await db.execute(hunter_query)).scalar_one()

    if triage_data.status == BugReportStatus.ACCEPTED:
        if not (program.min_reward <= triage_data.reward_amount <= program.max_reward):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Награда должна быть от {program.min_reward} до {program.max_reward}.",
            )
        reward_diff = triage_data.reward_amount - bug_report.reward_amount
        hunter.rewards += reward_diff
        bug_report.reward_amount = triage_data.reward_amount
    else:
        hunter.rewards -= bug_report.reward_amount
        bug_report.reward_amount = 0

    bug_report.severity = triage_data.severity
    bug_report.status = triage_data.status

    await db.commit()
    await db.refresh(bug_report)
    return bug_report


@router.post(
    "/bug-reports/{report_id}/comments",
    status_code=status.HTTP_201_CREATED,
    response_model=CommentToBugReportResponse,
)
async def create_comment_to_report(
    comment_data: CommentToBugReport,
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    query = select(BugReport).where(BugReport.id == report_id)
    result = await db.execute(query)
    bug_report = result.scalar_one_or_none()
    if bug_report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Баг отчёт не найден.",
        )
    if bug_report.user_id != current_user.id:
        await verify_program_reports_access(bug_report.program_id, current_user, db)
    comment = CommentBugReport(
        user_id=current_user.id,
        bug_report_id=report_id,
        description=comment_data.description,
    )
    bug_report.comments_count += 1
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment


@router.get(
    "/bug-reports/{report_id}/comments",
    status_code=status.HTTP_200_OK,
    response_model=list[CommentsBugReportList],
)
async def read_comments_report(
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    query = select(BugReport).where(BugReport.id == report_id)
    result = await db.execute(query)
    bug_report = result.scalar_one_or_none()
    if bug_report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Баг отчёт не найден.",
        )
    if bug_report.user_id != current_user.id:
        await verify_program_reports_access(bug_report.program_id, current_user, db)
    comments_query = (
        select(CommentBugReport)
        .where(CommentBugReport.bug_report_id == report_id)
        .order_by(CommentBugReport.created_at.asc())
    )
    result_comments = await db.execute(comments_query)
    comments = result_comments.scalars().all()
    return comments