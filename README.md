# AETHRIX

## Cascading Failure Simulation and Infrastructure Resilience Analysis Platform

**ENGINEERED FOR SYSTEM RESILIENCE.**

AETHRIX is a local engineering control room for modelling directed infrastructure dependencies, simulating deterministic cascading failures, comparing protective interventions, and exporting evidence-based reports. It is designed for technical review and academic demonstration—not as a live production monitoring system or an AI prediction service.

> **Current status:** the implemented product includes the infrastructure designer, simulation control room, What-if Laboratory, analytics, PDF/CSV reporting, and 32 passing backend tests. Data stores are process-local; restarting the API clears edits, scenarios, and simulation history.

## Product overview

Infrastructure failures rarely remain isolated. A provider outage can affect dependent services through a chain of weighted relationships. AETHRIX makes those relationships explicit, executes a reproducible round-based cascade, and reports the measurable impact.

### Implemented capabilities

| Capability | What is implemented |
|---|---|
| Infrastructure Designer | Cytoscape graph view, search/filter, node and dependency CRUD, validation |
| Simulation Control Room | Initial failure selection, backend execution, event timeline replay, pause/resume/step/reset |
| Impact analytics | Failed/degraded/healthy counts, affected percentage, criticality-weighted impact, resilience score, propagation depth |
| What-if Laboratory | Component hardening and dependency isolation on isolated graph copies |
| Scenario comparison | Baseline/intervention metrics, deltas, improvement flag, execution history |
| Reporting | Simulation PDF/CSV exports and scenario comparison PDF/CSV exports |
| Network analytics | Category/status distributions, connectivity, critical components, degree and betweenness centrality |

## Product preview

No screenshots are committed because no verified screenshot assets are currently stored in the repository. Capture genuine views after starting the application:

1. Command Centre at `http://localhost:5173`.
2. Infrastructure Designer with the sample network loaded.
3. Simulation Control Room after a real simulation run.
4. What-if Laboratory with baseline/intervention results.
5. Simulation Reports with a completed export available.

## Architecture

```mermaid
flowchart LR
    User[Operator] --> UI[React + TypeScript]
    UI --> API[FastAPI /api/v1]
    API --> Schema[Pydantic schemas]
    Schema --> Stores[Process-local stores]
    Stores --> Engine[NetworkX simulation engine]
    Engine --> Analytics[Impact + centrality analytics]
    Stores --> Reports[ReportLab PDF + CSV]
    Analytics --> UI
    Reports --> UI
    SQL[(SQLAlchemy foundation)] -. future durable repository .-> Stores
```

This diagram reflects the current implementation. SQLAlchemy is a foundation dependency; no active database schema or database initialization path exists yet. See [`docs/diagrams/system-architecture.mmd`](docs/diagrams/system-architecture.mmd).

## How it works

```mermaid
flowchart LR
    A[Create infrastructure] --> B[Configure dependencies] --> C[Select failure]
    C --> D[Run simulation] --> E[Replay events] --> F[Inspect impact]
    F --> G[Apply intervention] --> H[Compare variants] --> I[Export report]
```

See [`docs/diagrams/application-workflow.mmd`](docs/diagrams/application-workflow.mmd) for the source diagram.

## Infrastructure graph model

The graph is directed from **provider → dependent**. Nodes contain:

- `id`, `name`, and infrastructure `category`;
- `criticality` from 1 to 10;
- `vulnerability_threshold` from 0 to 1;
- current `status` (`healthy`, `degraded`, or `failed`);
- optional metadata.

Edges contain `source`, `target`, `dependency_strength`, and an optional dependency type. Graph validation rejects duplicate IDs, missing edge references, self-dependencies, and invalid strengths.

## Cascading-failure methodology

```mermaid
flowchart TD
    Request[SimulationRequest] --> Validate[Validate graph and parameters]
    Validate --> Copy[Build isolated graph copy]
    Copy --> Inject[Inject initial failures]
    Inject --> Evaluate[Evaluate failed incoming ratio]
    Evaluate --> Decision{Ratio >= threshold?}
    Decision -- yes --> Failed[Mark failed]
    Decision -- no, ratio > 0 --> Degraded[Mark degraded]
    Decision -- no ratio --> Healthy[Remain healthy]
    Failed --> Continue{New changes?}
    Degraded --> Continue
    Healthy --> Continue
    Continue -- yes --> Evaluate
    Continue -- no --> Metrics[Calculate metrics and return snapshot]
```

For each round, a dependent's failed incoming ratio is `failed incoming strength / total incoming strength`. A nonzero ratio below the threshold degrades a node; a ratio at or above the threshold fails it. Updates are applied from a previous-round snapshot, and execution stops when no new status changes occur. See [`docs/simulation-methodology.md`](docs/simulation-methodology.md).

## Resilience metrics

| Metric | Formula / meaning |
|---|---|
| Impacted nodes | Degraded nodes + failed nodes |
| Affected percentage | `impacted nodes / total nodes × 100` |
| Weighted impact | Healthy `0`, degraded `criticality × 0.5`, failed `criticality × 1.0` |
| Resilience score | `100 × (1 - weighted impact / total criticality)`, clamped to 0–100 |
| Propagation depth | Maximum directed dependency distance from an initial failure to an impacted node |

These are deterministic graph calculations. AETHRIX does not claim AI prediction, recovery modelling, or live infrastructure telemetry.

## What-if scenario analysis

```mermaid
flowchart LR
    Snapshot[Saved network snapshot] --> Baseline[Baseline: original graph]
    Snapshot --> Intervention[Intervention: isolated copy]
    Hardening[Increase vulnerability threshold] --> Intervention
    Isolation[Remove selected dependency edge] --> Intervention
    Baseline --> Compare[Compare stored SimulationResponses]
    Intervention --> Compare
    Compare --> Output[Metric deltas and improvement flag]
```

Interventions affect real simulation inputs. They never mutate the source network. The comparison includes failed/degraded counts, impacted percentage, propagation depth, event count, and resilience score where those values exist in the stored executions.

## Technical diagrams

The Mermaid source files are maintained under [`docs/diagrams/`](docs/diagrams/):

1. [`system-architecture.mmd`](docs/diagrams/system-architecture.mmd) — services and data flow.
2. [`application-workflow.mmd`](docs/diagrams/application-workflow.mmd) — operator journey.
3. [`cascade-propagation.mmd`](docs/diagrams/cascade-propagation.mmd) — illustrative initial/propagated/unaffected graph.
4. [`simulation-engine.mmd`](docs/diagrams/simulation-engine.mmd) — actual propagation lifecycle.
5. [`scenario-comparison.mmd`](docs/diagrams/scenario-comparison.mmd) — baseline/intervention isolation.
6. [`data-flow.mmd`](docs/diagrams/data-flow.mmd) — request and result movement.
7. [`entity-relationship.mmd`](docs/diagrams/entity-relationship.mmd) — in-memory response relationships; no active database schema.
8. [`runtime-architecture.mmd`](docs/diagrams/runtime-architecture.mmd) — local browser/Vite/Uvicorn runtime.

## Technology stack

- **Frontend:** React 18, TypeScript, Vite, Cytoscape.js, Recharts, Framer Motion, Lucide React.
- **Backend:** Python, FastAPI, Pydantic v2, NetworkX, ReportLab, Uvicorn.
- **Testing:** Pytest, FastAPI TestClient, Vitest, React Testing Library.
- **Persistence status:** process-local stores; SQLAlchemy is present as a future repository foundation, not an active persistence layer.

## Windows installation and setup

See the complete [`docs/installation.md`](docs/installation.md). The essential commands are:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000
```

In a second terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open [http://localhost:5173](http://localhost:5173). Backend health is [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health), and interactive API documentation is [http://localhost:8000/docs](http://localhost:8000/docs).

## API reference

All routes are prefixed with `/api/v1`.

### System and dashboard

- `GET /health`
- `GET /dashboard/summary`
- `GET /dashboard/activity`

### Network

- `GET /network`
- `GET /network/nodes/{node_id}`
- `POST /network/nodes`
- `PUT /network/nodes/{node_id}`
- `DELETE /network/nodes/{node_id}`
- `POST /network/edges`
- `DELETE /network/edges/{source}/{target}`
- `POST /networks/validate`

### Simulations and analytics

- `POST /simulations` or `/simulations/run`
- `GET /simulations`
- `GET /simulations/{simulation_id}`
- `GET /simulations/{simulation_id}/events`
- `GET /simulations/{simulation_id}/results`
- `GET /simulations/{simulation_id}/analytics`
- `GET /simulations/{simulation_id}/report/pdf`
- `GET /simulations/{simulation_id}/report/csv`
- `GET /analytics/network`

### Scenarios and reports

- `POST/GET /scenarios`
- `GET/PUT/DELETE /scenarios/{scenario_id}`
- `POST /scenarios/{scenario_id}/duplicate`
- `POST /scenarios/{scenario_id}/run`
- `GET /scenarios/{scenario_id}/executions`
- `POST /scenarios/compare`
- `GET /scenarios/{scenario_id}/report/pdf`
- `GET /scenarios/{scenario_id}/report/csv`

## Project structure

```text
backend/app/engine/       Graph construction, propagation, metrics, simulation
backend/app/services/     Network, simulation, scenario, reporting stores/services
backend/app/schemas/      Pydantic API contracts
backend/tests/            Backend unit and API tests
frontend/src/app/         Application shell and navigation
frontend/src/features/    Designer, control room, scenarios, reports
frontend/src/services/    Typed API client
docs/diagrams/            Mermaid architecture and methodology sources
scripts/                  Windows startup helpers
```

## Testing and validation

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
cd frontend
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run test -- --run
npm.cmd run build
```

The backend suite has been run successfully with **32 passed**. Frontend checks require Node.js/npm on the host. The test environment may emit third-party deprecation warnings; these are not test failures.

## Limitations and assumptions

- Network, scenario, and simulation history are process-local and reset when the API process stops.
- No active database schema, migrations, or database initialization path exists.
- Recovery transitions are not modeled.
- The sample network is demonstration data, not a live city or operational network.
- PDF/CSV reports reproduce stored execution data; they do not predict future incidents.
- No authentication or authorization layer is implemented for this local demonstration application.

## Roadmap

The next engineering milestones are durable SQLAlchemy-backed persistence, recovery modelling, authentication, production deployment configuration, and browser end-to-end coverage. See [`docs/development-roadmap.md`](docs/development-roadmap.md).

## Contributing

Keep graph and simulation changes covered by backend tests, keep frontend API contracts typed, update the relevant Mermaid source when architecture changes, and disclose unsupported capabilities rather than presenting placeholders as working features.

## License and acknowledgements

AETHRIX is distributed under the license in [`LICENSE`](LICENSE). The project uses FastAPI, NetworkX, Pydantic, React, Vite, Cytoscape.js, Recharts, ReportLab, Pytest, and React Testing Library.
