# Day 4 report

## Implemented

- Added a Simulation Control Room page reachable from the existing sidebar.
- Added backend simulation history snapshots with stable IDs and retrieval endpoints.
- Added exact event-sequence playback with start, pause, resume, step, reset, status, playback time, round, and depth indicators.
- Reused the Day 2 deterministic engine and Day 3 authoritative network as the only simulation input.
- Added Cytoscape graph state updates driven by actual backend events.
- Added chronological event timeline selection and critical affected-component analysis based on configured criticality.
- Added backend tests for simulation creation, event/result retrieval, history listing, deterministic event order, and network isolation.
- Added frontend tests for control-room loading and actual-result playback.

## Simulation lifecycle

1. The control room loads the current network from `GET /api/v1/network`.
2. The selected network is sent to `POST /api/v1/simulations` with one initial failure ID.
3. The backend builds an isolated graph snapshot and delegates to the Day 2 propagation engine.
4. The full result and event timeline are stored under a stable simulation ID.
5. The frontend replays the returned events. Playback controls move the cursor only; they do not fabricate or recalculate events.

## Metrics

The control room displays backend-provided failed/degraded counts, impacted percentage, resilience score, and propagation depth. Critical affected components are a frontend-derived ranking of affected final statuses using each node's configured criticality. Playback time is explicitly a frontend visualization metric, not engine execution time.

## Persistence and limitations

Simulation history is process-local because the existing project did not have a database repository. Results remain available across frontend reloads while the backend process remains active. Durable SQLAlchemy persistence, recovery actions, and incremental server-side execution are Day 5 recommendations.

## Verification

The editor reports no TypeScript diagnostics in modified control-room files, and `git diff --check` passes. Automated execution remains unavailable because Node.js/npm and pytest are not installed; the provisioned Python interpreter is blocked by Windows Application Control. No tests are reported as passed without execution.
