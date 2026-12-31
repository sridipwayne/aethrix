# Day 5 report

## Implemented

- Added the What-if Laboratory page with scenario configuration, intervention builder, baseline/intervention execution, comparison visualization, and saved scenario history.
- Added stable scenario identifiers, scenario editing, duplication, deletion, execution history, and comparison API contracts.
- Added two transparent interventions with real engine effects: component hardening and dependency isolation.
- Added isolated intervention execution through the existing Day 4 `SimulationStore` and Day 2 deterministic propagation engine.
- Added Recharts comparison output using actual baseline and intervention metrics.
- Added backend scenario tests and a frontend laboratory test.

## Intervention effects

Component hardening increases a target node's `vulnerability_threshold` by the configured amount, capped at `1.0`. Dependency isolation removes the configured provider-to-dependent edge from the intervention graph. Both operations run on a deep-copied network snapshot; neither changes the saved infrastructure network.

## Comparison methodology

The comparison reports baseline value, intervention value, absolute delta (`intervention - baseline`), and percentage delta when the baseline denominator is nonzero. An intervention is marked improved only when failed nodes and degraded nodes do not increase, resilience score does not decrease, and at least one outcome strictly improves. Equal or worse outcomes are shown honestly as no improvement.

The existing weighted resilience score remains authoritative: `100 × (1 - criticality_weighted_impact / total_criticality)`, clamped to `0..100`.

## API

- `POST /api/v1/scenarios`
- `GET /api/v1/scenarios`
- `GET/PUT/DELETE /api/v1/scenarios/{scenario_id}`
- `POST /api/v1/scenarios/{scenario_id}/duplicate`
- `POST /api/v1/scenarios/{scenario_id}/run`
- `GET /api/v1/scenarios/{scenario_id}/executions`
- `POST /api/v1/scenarios/compare`

## Verification

The editor reports no TypeScript errors in the modified laboratory files. `git diff --check` is used before commit. Automated test and production-build execution remains unavailable because Node.js/npm and pytest are not installed in this environment; no tests are reported as passed without execution.

## Known limitations

Scenario and execution history are process-local because the existing repository has no durable database layer. Recovery actions, capacity modelling, and additional intervention types are not exposed because the current engine does not model them. Durable SQLAlchemy persistence is recommended for Day 6.
