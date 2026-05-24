from fastapi import APIRouter

from app.routers.calls_end_reasons import router as calls_end_reasons_router
from app.routers.export_calls_end import router as export_calls_end_router
from app.routers.performance import router as performance_router

router = APIRouter(prefix="/reports/agents", tags=["agents"])
router.include_router(performance_router)
router.include_router(calls_end_reasons_router)
router.include_router(export_calls_end_router)
