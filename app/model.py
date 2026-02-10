from sqlalchemy import Column, Integer, String,Float, DateTime,ForeignKey, func # type: ignore
from app.database import Base
from datetime import datetime
from sqlalchemy.orm import relationship


# Modèle User
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    telephone = Column(String, unique=True, index=True, nullable=True)
    pays = Column(String, nullable=True)
    profession = Column(String, nullable=True)
    password = Column(String, nullable=False)
    date_publication = Column(DateTime, server_default=func.now())
    transactions = relationship("Transaction", back_populates="utilisateur")

# Model Document
class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    prix = Column(Float, nullable=False)
    pdf_path = Column(String, nullable=False)
    vendeur_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date_publication = Column(DateTime, server_default=func.now())
    transactions = relationship("Transaction", back_populates="document")

# Model de transaction
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    montant = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # "achat" ou "vente"
    utilisateur_id = Column(Integer, ForeignKey("users.id"))
    document_id = Column(Integer, ForeignKey("documents.id"))
    date = Column(DateTime, default=datetime.utcnow)

    utilisateur = relationship("User", back_populates="transactions")
    document = relationship("Document", back_populates="transactions")

