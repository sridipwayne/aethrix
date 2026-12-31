from datetime import datetime, timedelta, timezone

from backend.app.schemas.dashboard import ActivityResponse, DashboardSummary


def get_summary() -> DashboardSummary:
    return DashboardSummary(total_nodes=128, healthy_nodes=109, degraded_nodes=14, failed_nodes=5, network_health=84.6)


def get_activity() -> ActivityResponse:
    now = datetime.now(timezone.utc)
    return ActivityResponse(events=[
        {"id": "evt-001", "timestamp": now - timedelta(minutes=12), "title": "Topology baseline refreshed", "detail": "Demonstration topology is ready for a future simulation run.", "severity": "info"},
        {"id": "evt-002", "timestamp": now - timedelta(minutes=38), "title": "Regional transformer degraded", "detail": "North grid cluster reports reduced resilience margin.", "severity": "warning"},
        {"id": "evt-003", "timestamp": now - timedelta(hours=1), "title": "Backup route unavailable", "detail": "A demonstration dependency path requires operator review.", "severity": "critical"},
    ])
