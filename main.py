from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.core.database import Base, engine

from src.users.models import UserModel
from src.programs.models import VendorProgram
from src.invites.models import ProgramInvite
from src.reports.models import BugReport, CommentBugReport

from src.users.router import router as users_router
from src.programs.router import router as programs_router
from src.invites.router import router as invites_router
from src.reports.router import router as reports_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Bug Bounty Platform API", lifespan=lifespan)

app.include_router(users_router)
app.include_router(programs_router)
app.include_router(invites_router)
app.include_router(reports_router)