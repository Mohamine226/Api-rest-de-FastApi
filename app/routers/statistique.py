from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from datetime import datetime
from pydantic import BaseModel
from app.database import get_db
from app.model import User, Document

router = APIRouter(
    prefix="/api/statistiques",
    tags=["statistiques"]
)

class Statistiqueglobal(BaseModel):
    total_users: int
    total_documents: int


@router.get("/global", response_model=Statistiqueglobal)
async def compte(db: AsyncSession = Depends(get_db)):
    result_users = (await db.execute(select(func.count()).select_from(User)))
    total_users = result_users.scalar() or 0

    result_docs = (await db.execute(select(func.count()).select_from(Document)))
    total_documents = result_docs.scalar() or 0

    return Statistiqueglobal(
        total_users=total_users or 0,
        total_documents=total_documents or 0
    )

