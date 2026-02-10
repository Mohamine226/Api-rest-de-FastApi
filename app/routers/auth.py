from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException # type: ignore
from sqlalchemy.ext.asyncio import AsyncSession # type: ignore
from sqlalchemy.future import select # type: ignore
from pydantic import BaseModel, EmailStr # type: ignore
from app.database import get_db, engine
from app.model import User

router = APIRouter(prefix="/auth", tags=["auth"])


#  Schéma pour la connexion
class LoginRequest(BaseModel):
    identifier: str
    password: str

    

@router.post("/login")
async def login(connexion : LoginRequest, db : AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).filter((User.email == connexion.identifier) | ( User.telephone == connexion.identifier))
    )
    user = result.scalars().first()
    if not user or user.password != connexion.password:
        return {"status": "error", "message": "Email ou mot de passe incorrect"}
    
@router.post("/logaut")
async def logout( identifier: str, db : AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.email == identifier | User.telephone == identifier))
    user = result().filter()
    if not user:
        raise HTTPException(status_code=404, detail="Session introuvable")

    user.is_active = False
    await db.commit()

    return {"status": "success", "message": "Déconnecté"}