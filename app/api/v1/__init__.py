from fastapi import APIRouter

from app.api.v1.customers import router as customer_router
from app.api.v1.tickets import router as ticket_router

api_router = APIRouter()

api_router.include_router(customer_router)
api_router.include_router(ticket_router)