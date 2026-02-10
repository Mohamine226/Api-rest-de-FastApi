from fastapi import APIRouter, Depends, HTTPException # type: ignore
from sqlalchemy.ext.asyncio import AsyncSession # type: ignore
from sqlalchemy.future import select # type: ignore
from app.database import get_db, engine
from app.model import User
from datetime import datetime
from pydantic import BaseModel, EmailStr # type: ignore
import re

router = APIRouter(prefix="/users", tags=["users"])




# Schémas Pydantic
class UserCreate(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    pays: str
    profession: str
    password: str

class UserResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    pays: str
    profession: str
    password: str
    date_publication: datetime

    model_config = {
        "from_attributes": True  # équivalent de orm_mode en Pydantic v2
    }


# Endpoints
@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    # Vérifier si l'email existe déjà
    result = await db.execute(select(User).where(User.email == user.email))
    exists = result.scalars().first()
    if exists:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    
    result = await db.execute(select(User).where(User.telephone == user.telephone))
    exists = result.scalars().first()
    if exists:
        raise HTTPException(status_code=400, detail="Numero déja utilisé")

    db_user = User(
        nom=user.nom,
        prenom=user.prenom,
        email=user.email,
        telephone=user.telephone,
        pays=user.pays,
        profession=user.profession,
        password=user.password,  
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    return db_user

@router.get("/", response_model=list[UserResponse])
async def list_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()

@router.delete("/{user_id}")
async def delete_user(user_id : int, db : AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail = "Utilisateur introuvable")
    
    await db.delete(user)
    await db.commit()
    return {"status": "success", "message": f"Utilisateur {user_id} supprimé"}

# 🔹 Changement de mot de passe
def is_password_valid(password: str) -> bool:
    """
    Vérifie que le mot de passe contient :
    - au moins 8 caractères
    - une majuscule
    - une minuscule
    - un chiffre
    - un caractère spécial
    """
    regex = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$'
    return re.match(regex, password) is not None

@router.post("/change-password")
async def change_password(user_id: int, old_password: str, new_password: str, db: AsyncSession = Depends(get_db)):
    if not is_password_valid(new_password):
        raise HTTPException(status_code=400, detail="Mot de passe trop faible")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    if user.password != old_password:  # ⚠️ comparer avec hash plus tard
        raise HTTPException(status_code=400, detail="Ancien mot de passe incorrect")

    user.password = new_password  # ⚠️ à remplacer par un hash
    await db.commit()
    await db.refresh(user)

    return {"status": "success", "message": "Mot de passe changé avec succès"}