import pytest

from backend.app.schemas.network import NetworkDefinition


@pytest.fixture
def chain_network() -> NetworkDefinition:
    return NetworkDefinition(
        nodes=[
            {"id": "power", "name": "Power", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5},
            {"id": "hospital", "name": "Hospital", "category": "Healthcare", "criticality": 8, "vulnerability_threshold": 0.5},
            {"id": "dispatch", "name": "Dispatch", "category": "Emergency Services", "criticality": 6, "vulnerability_threshold": 0.5},
            {"id": "isolated", "name": "Isolated", "category": "Other", "criticality": 2, "vulnerability_threshold": 0.5},
        ],
        edges=[
            {"source": "power", "target": "hospital", "dependency_strength": 1.0},
            {"source": "hospital", "target": "dispatch", "dependency_strength": 1.0},
        ],
    )
