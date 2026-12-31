# AETHRIX

**ENGINEERED FOR SYSTEM RESILIENCE.**

AETHRIX is a cascading failure simulation and infrastructure resilience analysis platform. Day 3 adds an interactive infrastructure designer backed by the deterministic NetworkX dependency graph engine and FastAPI.

## Product status

Implemented: responsive overview dashboard, reusable dark engineering design system, typed API client, deterministic graph simulation engine, graph validation, propagation event timelines, impact metrics, simulation history, an interactive Cytoscape infrastructure designer, network CRUD, dependency management, search/filtering, a live failure-propagation control room, a what-if laboratory with explainable interventions and scenario comparison, reproducible PDF/CSV reporting, and graph/simulation analytics. Recovery algorithms and durable database persistence remain explicit limitations.

## Day 3 infrastructure designer

Open **Infrastructure Designer** from the sidebar to work with the authoritative backend graph. The workspace loads a 16-component, 19-dependency smart-city demonstration network marked as DEMO DATA. Users can add, edit, delete, and inspect components; create and remove directional dependencies; search and filter the graph; select nodes or edges; zoom, fit, and reset the Cytoscape layout; and refresh from the API.

The backend uses the existing Day 2 `NetworkDefinition` as its single graph representation. CRUD changes are validated using the same duplicate-ID, missing-reference, self-dependency, and dependency-strength rules used by the simulation engine. Storage is process-local for Day 3 because Day 1 did not establish a database repository; changes survive frontend reloads while the API process remains running. A durable SQLAlchemy repository is a Day 4 hardening item.

## Day 2 simulation model

The infrastructure graph is directed using `provider → dependent` edges. Each node has a criticality score, vulnerability threshold, current status, and optional metadata. During a simulation, selected initial failures are applied first; each subsequent round evaluates a snapshot of the previous round. A dependent's failed dependency ratio is the failed incoming strength divided by total incoming strength. A nonzero ratio below its threshold degrades the node; a ratio at or above the threshold fails it. Isolated nodes remain healthy, failed nodes never recover, and cycles terminate when a round produces no new status changes.

Impact metrics are calculated from final statuses: impacted nodes are degraded plus failed nodes; weighted impact uses healthy `0`, degraded `0.5`, and failed `1.0`; resilience is `100 × (1 - weighted impact / total criticality)`, clamped to `0..100`. Propagation depth is the maximum directed dependency hop from an initial failure to any impacted node.

## API

- `POST /api/v1/simulations/run` runs a request-local simulation.
- `POST /api/v1/networks/validate` validates node and edge references and reports graph information.
- `GET /api/v1/simulations/example-network` returns clearly labelled sample infrastructure data.
- `GET /api/v1/network` retrieves the editable infrastructure graph.
- `GET /api/v1/network/nodes/{node_id}` retrieves node details and connected dependencies.
- `POST /api/v1/network/nodes` creates a component.
- `PUT /api/v1/network/nodes/{node_id}` updates a component.
- `DELETE /api/v1/network/nodes/{node_id}` removes a component and connected edges.
- `POST /api/v1/network/edges` creates a directional dependency.
- `DELETE /api/v1/network/edges/{source}/{target}` removes a dependency.
- `GET /api/v1/simulations/{simulation_id}/report/pdf` downloads a simulation PDF report.
- `GET /api/v1/simulations/{simulation_id}/report/csv` downloads event and metric CSV data.
- `GET /api/v1/scenarios/{scenario_id}/report/pdf` downloads a comparison PDF after both variants run.
- `GET /api/v1/scenarios/{scenario_id}/report/csv` downloads comparison CSV data.
- `GET /api/v1/analytics/network` returns category, status, connectivity, criticality, and centrality metrics.
- `GET /api/v1/simulations/{simulation_id}/analytics` returns stored simulation analysis.

## Day 4 simulation control room

Open **Simulation Control Room** from the sidebar to run the Day 2 engine against the current Day 3 network. Select an initial failure, start the backend simulation, and use pause, resume, step, and reset to replay the exact returned event sequence. Cytoscape node states update only from backend events. Playback time is a frontend visualization metric and is clearly separate from backend execution.

Simulation snapshots are isolated from the source network and are available through:

- `POST /api/v1/simulations`
- `GET /api/v1/simulations`
- `GET /api/v1/simulations/{simulation_id}`
- `GET /api/v1/simulations/{simulation_id}/events`
- `GET /api/v1/simulations/{simulation_id}/results`

The control room does not expose severity, recovery, or protection controls because those capabilities do not exist in the Day 2 engine. Simulation history is process-local until the planned durable persistence milestone.

## Day 5 What-if Laboratory

The **What-if Laboratory** compares two executions from the same saved network snapshot. The baseline uses the original graph. The intervention run applies only configured, model-backed interventions to an isolated copy:

- **Component hardening:** increases a target component's `vulnerability_threshold`, making it require a larger failed dependency ratio before failing.
- **Dependency isolation:** removes one selected provider-to-dependent edge from the intervention graph, preventing that relationship from contributing to propagation.

The laboratory stores scenario configuration separately from execution results and compares actual failed/degraded counts, impacted percentage, propagation depth, event count, and resilience score. Scenario history is process-local until durable persistence is added.

Scenario endpoints include `POST/GET /api/v1/scenarios`, `GET/PUT/DELETE /api/v1/scenarios/{scenario_id}`, `POST /api/v1/scenarios/{scenario_id}/run`, `GET /api/v1/scenarios/{scenario_id}/executions`, and `POST /api/v1/scenarios/compare`.

## Technology

- Frontend: React, TypeScript, Vite, Tailwind CSS, Cytoscape.js foundation, Framer Motion, Recharts, Lucide React
- Backend: Python, FastAPI, Pydantic, NetworkX foundation, SQLAlchemy foundation, SQLite foundation
- Testing: Vitest, React Testing Library, Pytest

## Repository structure

```text
frontend/   React/Vite command centre
backend/    Versioned FastAPI service
docs/       Architecture, roadmap, and milestone report
scripts/    Windows development helpers
```

## Windows setup

Install Node.js 20+ and Python 3.11+ first, then from the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
cd frontend
npm install
cd ..
```

Start the API in one terminal:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --reload --port 8000
```

Start the frontend in another:

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`. The API exposes OpenAPI documentation at `http://localhost:8000/docs`.

## Checks

```powershell
cd frontend
npm run lint
npm run typecheck
npm run test -- --run
npm run build
cd ..
.\.venv\Scripts\Activate.ps1
pytest backend/tests -q
```

## Roadmap

See [docs/development-roadmap.md](docs/development-roadmap.md). The next milestone adds durable persistence and recovery modelling.
