from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form # type: ignore
from sqlalchemy.ext.asyncio import AsyncSession # type: ignore
from sqlalchemy.future import select # type: ignore
from app.database import get_db # type: ignore
from app.model import Document # type: ignore
from pydantic import BaseModel, EmailStr # type: ignore
from datetime import datetime
from typing import Optional
from pathlib import Path
import uuid
import unicodedata, re

router = APIRouter( prefix="/documents", tags=["documents"])

# Schema pour publier un document
class DocumentCreate (BaseModel):
    id : int
    title : str
    prix : float
    pdf_path : str

# Schema pour recuper un document
class DocumentReponse (BaseModel):
    id : int
    title : str
    prix :float
    pdf_path : str
    date_publication : datetime

    class Config:
        from_attributes = True


# Publier un document
@router.post("/{vendeur_id}/upload", response_model=DocumentCreate)
async def publier_document_upload(
    vendeur_id: int,
    title: str = Form(...),
    prix: float = Form(...),
    pdf: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    # Nettoyage du nom de fichier
    def clean_filename(filename: str) -> str:
        nfkd = unicodedata.normalize("NFKD", filename)
        no_accents = "".join([c for c in nfkd if not unicodedata.combining(c)])
        return re.sub(r"[^a-zA-Z0-9._-]", "_", no_accents)

    # Dossier d’upload
    UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
    UPLOAD_DIR.mkdir(exist_ok=True)

    # Générer un nom unique
    pdf_name = f"{uuid.uuid4()}_{clean_filename(pdf.filename)}"
    pdf_path = UPLOAD_DIR / pdf_name

    # Sauvegarder le fichier
    with open(pdf_path, "wb") as f:
        f.write(await pdf.read())

    # URL publique
    pdf_url = f"http://127.0.0.1:8000/uploads/{pdf_name}"

    # Créer l’objet Document
    nouveau_doc = Document(
        title=title,
        prix=prix,
        pdf_path=pdf_url,
        vendeur_id=vendeur_id
    )


    db.add(nouveau_doc)
    await db.commit()
    await db.refresh(nouveau_doc)

    return nouveau_doc

#  Récupérer tous les documents
@router.get("/all", response_model=list[DocumentReponse])
async def get_documents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document))
    return result.scalars().all()

#  Récupérer tous les documents (avec search)
@router.get("/", response_model=list[DocumentReponse])
async def get_documents(search: str | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Document)
    if search:
        search_pattern = f"%{search}%"
        stmt = stmt.where(Document.title.ilike(search_pattern))
    result = await db.execute(stmt)
    return result.scalars().all()

# Récuperer les document par vendeur
@router.get("/{vendeur_id}", response_model=list[DocumentReponse])
async def get_documents_par_vendeur_id(vendeur_id : int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.vendeur_id == vendeur_id))
    return result.scalars().all()

# Filtrer les document par prix
@router.get("/prix/{prix}", response_model=list[DocumentReponse])
async def get_document_par_prix(prix: float, db: AsyncSession = Depends(get_db)):
    montant = select(Document).where(Document.prix == prix)
    result = await db.execute(montant)
    return result.scalars().all()

# supprimer un document
@router.delete("/{doc_id}")
async def supprimer_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalars().first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document introuvable")
    
    try:
        upload_dir = Path(__file__).parent.parent / "uploads"
        if doc.pdf_path:
            pdf_file = upload_dir / Path(doc.pdf_path).name
            if pdf_file.exists():
                pdf_file.unlink()
    except Exception as e:
        print(f"Erreur suppression fichier: {e}")

    await  db.delete(doc)
    await db.commit()
    return {"status": "succes", "message": "Document supprimé"}


