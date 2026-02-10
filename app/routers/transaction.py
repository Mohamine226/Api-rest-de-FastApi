from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.model import Transaction, User
from pydantic import BaseModel
from datetime import datetime


router = APIRouter(
    prefix="/api/transactions",
    tags=["transactions"]
)

# Les differents class

class TransactionBase(BaseModel):
    montant: float
    type: str
    utilisateur_id: int
    document_id: int

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    date: datetime

    class Config:
        from_attributes = True



@router.post("/", response_model=TransactionResponse)
async def create_transaction( transaction: TransactionCreate, db: AsyncSession = Depends(get_db)):
    new_transaction = Transaction(**transaction.dict())
    db.add(new_transaction)
    await db.commit()
    await db.refresh(new_transaction)
    return new_transaction

@router.get("/api/{utilisateur_id}", response_model=list[TransactionResponse])
async def get_client_transaction(utilisateur_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction).where(Transaction.utilisateur_id == utilisateur_id)) 
    transaction = result.scalars().all()
    return transaction

@router.get("/", response_model=list[TransactionResponse])
async def get_transactions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction))
    return result.scalars().all()