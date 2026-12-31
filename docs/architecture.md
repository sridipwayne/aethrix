# AETHRIX architecture

## Runtime boundary

AETHRIX currently runs as a local React/Vite frontend and FastAPI/Uvicorn backend. The API validates requests with Pydantic, stores network/simulation/scenario snapshots in thread-safe process-local stores, and delegates graph execution to NetworkX. ReportLab and the CSV writer export stored results. SQLAlchemy is listed as a foundation dependency, but there are no active ORM models, migrations, or database initialization paths.

The complete source diagram set is in [`diagrams/`](./diagrams/). The simulation details are documented in [`simulation-methodology.md`](./simulation-methodology.md), and Windows commands are in [`installation.md`](./installation.md).

```mermaid
flowchart LR
  UI[React + TypeScript command centre] -->|typed fetch| API[FastAPI /api/v1]
  API --> DASH[Dashboard service]
  API --> STORE[Network CRUD store]
  UI -->|Cytoscape graph workspace| DESIGNER[Infrastructure Designer]
  DESIGNER --> API
  UI -->|event playback| CONTROL[Simulation Control Room]
  CONTROL --> API
  API --> SIM[Simulation service]
  API --> HISTORY[Simulation history store]
  UI -->|scenario configuration + comparison| LAB[What-if Laboratory]
  LAB --> API
  SIM --> BUILDER[Graph builder and validator]
  BUILDER --> GRAPH[(Request-local NetworkX DiGraph)]
  GRAPH --> PROP[Round-based propagation]
  PROP --> METRICS[Impact metrics]
  METRICS --> API
  SIM -. future .-> DB[(SQLite / SQLAlchemy)]
```

The frontend owns presentation and request state. The API owns validation, CORS, versioning, and service composition. `network.py` is the Day 3 authoritative process-local store used by both the designer CRUD routes and the sample-network route. `simulations.py` stores complete response snapshots by stable simulation ID. `graph_builder.py` converts validated Pydantic input to an isolated directed graph. `propagation.py` applies initial failures, evaluates a previous-round snapshot in sorted node order, and emits only actual status changes. `metrics.py` derives explainable analytics from the final graph and a breadth-first dependency traversal. No simulation graph or mutable simulation state is shared between requests.

```mermaid
sequenceDiagram
  participant Operator
  participant UI as React UI
  participant API as FastAPI
  participant Engine as Simulation engine
  Operator->>UI: Select initial failure
  UI->>API: POST network + failure IDs
  API->>Engine: Build isolated graph
  Engine->>Engine: Apply failures and propagate rounds
  Engine-->>API: Events, statuses, metrics
  API-->>UI: Typed simulation response
```

The control room consumes the returned `events` array for visualization playback. Pause, resume, step, and reset alter only the playback cursor; they do not recalculate or mutate the backend simulation.

Scenario runs follow the same engine path as Day 4. `ScenarioStore` keeps configuration and execution records separate, clones the scenario network, applies only validated interventions to the clone, and submits the resulting `SimulationRequest` to the existing `SimulationStore`. The original network and prior execution records are never mutated.
