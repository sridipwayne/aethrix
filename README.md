# AETHRIX

**ENGINEERED FOR SYSTEM RESILIENCE.**

AETHRIX is a cascading failure simulation and infrastructure resilience analysis platform. Day 1 establishes a production-oriented monorepo foundation and a command-centre overview dashboard backed by a typed FastAPI API.

## Day 1 status

Implemented: responsive overview dashboard, reusable dark engineering design system, typed API client, FastAPI health/summary/activity endpoints, loading and error states, tests, and architecture documentation. Simulation, network editing, recovery algorithms, and reporting remain future milestones.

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

See [docs/development-roadmap.md](docs/development-roadmap.md). The next milestone adds the interactive infrastructure designer and persists graph topology without claiming simulation functionality.
