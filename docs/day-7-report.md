# AETHRIX Day 7 Release Audit

Day 7 prepares the product for release with a documented audit trail, reproducible checks, and explicit limitations.

## Verified implementation areas

- Network CRUD validates duplicate IDs, missing references, self-dependencies, and edge strength.
- Simulations use isolated request snapshots and deterministic round-based propagation.
- Scenario interventions modify isolated copies and preserve the source graph.
- Simulation and scenario history endpoints return stored execution snapshots.
- Reporting exports are generated from stored simulation and comparison data.
- No credentials, local `.env` files, or uncontrolled filesystem paths are exported.

## Release limitations

- Persistence is process-local; restarting the API clears network edits, scenarios, and history.
- Recovery transitions are not modeled.
- Browser E2E tests require Node/npm and a running API/frontend pair.
- PDF generation requires the pinned ReportLab dependency to be installed.

## Windows release checks

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
pytest backend\tests -q
cd frontend
npm install
npm run typecheck
npm run lint
npm run test -- --run
npm run build
```

The release is ready only after the commands succeed on a machine with the required runtimes.
