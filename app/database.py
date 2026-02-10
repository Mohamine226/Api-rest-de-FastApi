from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# Base SQLite async
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./database.db"

# Création du moteur async
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL, echo=True, future=True
)

# Session async
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# Base pour les modèles
Base = declarative_base()

# Dépendance pour obtenir une session DB
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session