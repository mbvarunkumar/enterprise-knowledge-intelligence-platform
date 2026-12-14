import logging

from fastapi import FastAPI

from app.api.routes import auth, chat, sessions
from app.api.schemas import HealthResponse


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)


app = FastAPI(
    title="TechNova Enterprise Knowledge Intelligence Platform",
    description=(
        "Secure enterprise RAG platform with hybrid retrieval, "
        "reranking, conversational memory and role-based access."
    ),
    version="1.0.0"
)


app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(sessions.router)


@app.get("/", tags=["General"])
def root():

    return {
        "message": "Welcome to TechNova Knowledge Intelligence Platform",
        "documentation": "/docs",
        "version": "1.0.0"
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["General"]
)
def health_check():

    return {
        "status": "healthy",
        "service": "TechNova RAG API"
    }