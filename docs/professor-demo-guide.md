# AETHRIX Professor Demonstration Guide

## Simple explanation

AETHRIX models infrastructure as a directed dependency graph. A failure is injected into one component, then the engine evaluates dependent components in deterministic rounds. The result shows which components failed or degraded and how much of the network was affected.

## Demonstration sequence

1. Start FastAPI and the Vite frontend using the Windows commands in [README.md](../README.md).
2. Open **Infrastructure Designer** and explain provider-to-dependent edges.
3. Open **Simulation Control Room**, select a component, and run a simulation.
4. Pause, step, and resume the returned event timeline; point out that the UI replays backend events.
5. Open **What-if Laboratory**, run a baseline, add component hardening or dependency isolation, and run the intervention.
6. Compare the measured failed/degraded counts, affected percentage, propagation depth, and resilience score.
7. Open **Simulation Reports**, select a completed execution, and download PDF and CSV exports.
8. Explain that the report values are taken from stored execution snapshots, not fabricated demo numbers.

## Technical explanation

The backend is FastAPI with Pydantic schemas. NetworkX builds and validates the directed graph. The simulation engine uses round-based propagation: failed incoming dependency strength is divided by total incoming dependency strength and compared with a node vulnerability threshold. The reporting service serializes those same results with ReportLab and Python's CSV writer. Network analytics uses NetworkX degree and betweenness centrality.

## Questions and answers

- **Is this an AI prediction?** No. It is a deterministic graph simulation and analysis tool.
- **Does a restart preserve edits?** Not currently. The project deliberately documents process-local storage as a limitation until a durable repository milestone.
- **Does the engine model recovery?** No. Current runs model failure and degradation only.
- **Why are interventions credible?** Hardening changes a real threshold in an isolated network copy; dependency isolation removes a real edge from that copy.
