
from fastapi import FastAPI

app = FastAPI(
    title="Autonomous Customer Support Agent",
    description="AI-powered customer support automation platform",
    version="1.0.0",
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
