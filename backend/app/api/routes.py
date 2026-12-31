from fastapi import APIRouter

from backend.app.schemas.dashboard import ActivityResponse, DashboardSummary
from backend.app.services.dashboard import get_activity, get_summary

router = APIRouter()


@router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aethrix-api"}


@router.get("/dashboard/summary", response_model=DashboardSummary, tags=["dashboard"])
def dashboard_summary() -> DashboardSummary:
    return get_summary()


@router.get("/dashboard/activity", response_model=ActivityResponse, tags=["dashboard"])
def dashboard_activity() -> ActivityResponse:
    return get_activity()
