# Windows installation and operation

## Prerequisites

- Python 3.12 recommended for the pinned dependency set.
- Node.js LTS and npm.
- Git.

## Backend

```powershell
git clone https://github.com/sridipwayne/aethrix.git
cd aethrix
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000
```

If PowerShell blocks `Activate.ps1`, invoke `.venv\Scripts\python.exe` directly as shown above. No database initialization is required: current stores are process-local.

## Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`. The API is at `http://localhost:8000`, with OpenAPI docs at `http://localhost:8000/docs`.

## Tests and build

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
cd frontend
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run test -- --run
npm.cmd run build
```
