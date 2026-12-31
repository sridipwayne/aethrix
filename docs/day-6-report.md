# AETHRIX Day 6 Report

## Reporting architecture

Reports are generated from `SimulationStore` and `ScenarioStore` snapshots. The reporting service does not recompute or invent outcomes: it serializes the stored event timeline and impact metrics into CSV, and uses the same values for a printable PDF.

## Endpoints

- `GET /api/v1/simulations/{simulation_id}/report/pdf`
- `GET /api/v1/simulations/{simulation_id}/report/csv`
- `GET /api/v1/scenarios/{scenario_id}/report/pdf`
- `GET /api/v1/scenarios/{scenario_id}/report/csv`
- `GET /api/v1/analytics/network`
- `GET /api/v1/simulations/{simulation_id}/analytics`

PDF responses are `application/pdf` downloads and CSV responses are UTF-8-with-BOM `text/csv` downloads. Missing IDs return 404; comparison exports require both completed baseline and intervention executions.

## Analytics formulas

- Affected percentage = `(degraded + failed) / total nodes × 100`.
- Resilience score is the existing engine score based on criticality-weighted degraded and failed nodes.
- Propagation depth is the maximum directed dependency distance from an initial failure to an impacted node.
- Degree and betweenness centrality are calculated from the current NetworkX graph.

These are deterministic graph metrics, not AI predictions. Recovery is not modeled by the current engine. Stores remain process-local until a durable repository is introduced.

## Validation and tests

Added backend tests verify PDF content type and signature, CSV headers, analytics sourced from real stored results, and sample network size. The repository should be checked with:

```powershell
python -m pip install -r backend\requirements.txt
pytest backend\tests -q
cd frontend
npm run typecheck
npm run lint
npm run test -- --run
npm run build
```

On the development workstation used for this milestone, Windows Application Control blocked execution of the generated `.venv` Python executable and Node/npm were unavailable, so those commands could not be executed locally.
