"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.auth import router as auth_router
from app.api.v1.complaints import router as complaints_router
from app.api.v1.departments import router as departments_router
from app.api.v1.health import router as health_router
from app.api.v1.locations import router as locations_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.officers import router as officers_router
from app.api.v1.reports import router as reports_router
from app.api.v1.roads import router as roads_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.users import router as users_router
from app.api.v1.waste import router as waste_router
from app.api.v1.water import router as water_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(departments_router)
api_router.include_router(officers_router)
api_router.include_router(tasks_router)
api_router.include_router(locations_router)
api_router.include_router(complaints_router)
api_router.include_router(waste_router)
api_router.include_router(water_router)
api_router.include_router(roads_router)
api_router.include_router(analytics_router)
api_router.include_router(reports_router)
api_router.include_router(notifications_router)
api_router.include_router(admin_router)
