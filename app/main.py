
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.api.v1.customers import router as customer_router


app = FastAPI(
    title="Autonomous Customer Support Agent",
    description="AI-powered customer support automation platform",
    version="1.0.0",
)

app.include_router(
    customer_router,
    prefix="/api/v1",
)


@app.get("/")
async def root():
    return {
        "message": "Autonomous Customer Support Agent is running"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }


@app.get("/health/db")
async def database_health(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected"
    }
