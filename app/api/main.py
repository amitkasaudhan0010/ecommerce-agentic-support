
from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="ShopSmart AI Support API",
    description=(
        "Agentic AI-powered e-commerce customer support "
        "using LangGraph, Groq, and RAG."
    ),
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ShopSmart AI Support API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "ShopSmart",
    }


app.include_router(
    router,
    prefix="/api/v1",
    tags=["Customer Support"],
)
