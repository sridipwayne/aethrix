# Day 2 report

## Implemented

- Added Pydantic infrastructure node, dependency edge, network, event, and simulation response schemas.
- Added NetworkX directed graph construction and validation for duplicate IDs, self-dependencies, and missing edge references.
- Added deterministic round-based propagation with initial failures, degradation, threshold failures, cycle safety, sorted event ordering, and explainable reasons.
- Added impact analytics for counts, impacted percentage, criticality-weighted impact, resilience score, and BFS propagation depth.
- Added `POST /api/v1/simulations/run`, `POST /api/v1/networks/validate`, and `GET /api/v1/simulations/example-network`.
- Added a frontend simulation panel with sample network loading, initial-failure selection, real API execution, metrics, timeline, loading state, error state, and reset behavior.

## Design decisions

The graph follows `provider → dependent` semantics. Every request builds a fresh graph, so statuses cannot leak across simulations. Propagation uses a snapshot per round; newly failed nodes only affect the following round. Cycles are allowed and terminate when there are no new status changes.

## Tests

Backend tests cover graph validation, propagation, degradation, threshold failure, isolated nodes, multiple initial failures, cycles, determinism, event ordering, metrics, empty networks, and API behavior. Frontend tests preserve the Day 1 dashboard render path; the simulation client is integrated into the rendered application.

The current environment does not have Node.js/npm or Python/pytest available on PATH, so the suites could not be executed here. No test results are claimed as passed. Run the exact commands in the root README after installing the runtimes.

## Known limitations

The UI uses the sample network rather than an interactive graph editor. Simulation history is not persisted, and there is no recovery model, authentication, or real-time infrastructure feed.

## Day 3 readiness

Ready for the interactive infrastructure designer and graph visualization. The Day 2 API contracts provide the graph input and simulation result boundaries needed by that work.
