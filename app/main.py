from fastapi import FastAPI  # type: ignore
from app.routers import users, auth, documents, statistique, transaction
from fastapi.middleware.cors import CORSMiddleware # type: ignore


app = FastAPI(
    title="API",
    description="Backend FastAPI 🚀",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # Autorise toutes les origines (⚠️ à limiter en prod)
    allow_credentials=True,     # Autorise l’envoi de cookies/headers d’authentification
    allow_methods=["*"],        # Autorise toutes les méthodes HTTP (GET, POST, PUT, DELETE…)
    allow_headers=["*"],        # Autorise tous les headers (Content-Type, Authorization…)
)

# Inclure les routes
app.include_router(users.router)  
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(statistique.router)
app.include_router(transaction.router)

@app.get("/")
def home():
    return{"message":"Welcame to API" }