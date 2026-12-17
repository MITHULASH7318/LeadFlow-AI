from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.instagram import router as instagram_router
from app.api.website import router as website_router
from app.database.db import init_db
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Agentic lead capture, qualification, scoring, CRM storage "
        "and automated routing. Outbound delivery is simulated."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(instagram_router)
app.include_router(website_router)


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }