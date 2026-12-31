# AETHRIX

**ENGINEERED FOR SYSTEM RESILIENCE.**

AETHRIX is a cascading failure simulation and infrastructure resilience analysis platform. Day 2 adds a deterministic NetworkX dependency graph engine and a command-centre simulation workflow backed by FastAPI.

## Day 1 status

Implemented: responsive overview dashboard, reusable dark engineering design system, typed API client, deterministic graph simulation engine, graph validation, propagation event timelines, impact metrics, simulation endpoints, loading/error states, and tests. Network editing, recovery algorithms, persistence, and reporting remain future milestones.

## Day 2 simulation model

The infrastructure graph is directed using `provider → dependent` edges. Each node has a criticality score, vulnerability threshold, current status, and optional metadata. During a simulation, selected initial failures are applied first; each subsequent round evaluates a snapshot of the previous round. A dependent's failed dependency ratio is the failed incoming strength divided by total incoming strength. A nonzero ratio below its threshold degrades the node; a ratio at or above the threshold fails it. Isolated nodes remain healthy, failed nodes never recover, and cycles terminate when a round produces no new status changes.

Impact metrics are calculated from final statuses: impacted nodes are degraded plus failed nodes; weighted impact uses healthy `0`, degraded `0.5`, and failed `1.0`; resilience is `100 × (1 - weighted impact / total criticality)`, clamped to `0..100`. Propagation depth is the maximum directed dependency hop from an initial failure to any impacted node.

## Day 2 API

- `POST /api/v1/simulations/run` runs a request-local simulation.
- `POST /api/v1/networks/validate` validates node and edge references and reports graph information.
- `GET /api/v1/simulations/example-network` returns clearly labelled sample infrastructure data.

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

See [docs/development-roadmap.md](docs/development-roadmap.md). The next milestone adds the interactive infrastructure designer and graph visualization on top of the Day 2 engine.
