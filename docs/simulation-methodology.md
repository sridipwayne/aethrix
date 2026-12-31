# Simulation methodology

## Graph model

AETHRIX represents infrastructure as a directed graph. Each `InfrastructureNode` has an identifier, display name, category, criticality, vulnerability threshold, status, and optional metadata. Each `DependencyEdge` is a provider-to-dependent relationship with a dependency strength between 0 and 1.

## Propagation algorithm

1. Validate node identifiers, edge references, self-dependencies, and dependency strengths.
2. Copy the graph so a simulation cannot mutate the authoritative network.
3. Mark the selected initial failures as `failed` in round 0.
4. On each round, calculate each dependent's failed incoming ratio: `failed incoming strength / total incoming strength`.
5. If the ratio is zero, the node remains healthy. If it is above zero but below the vulnerability threshold, the node becomes degraded. If it reaches or exceeds the threshold, the node fails.
6. Apply changes from a snapshot of the previous round and continue until no new changes occur.
7. Record each transition as a `SimulationEvent` with round, reason, and ratio.

## Metrics

- **Impacted nodes:** degraded plus failed nodes.
- **Affected percentage:** `impacted nodes / total nodes × 100`.
- **Criticality-weighted impact:** degraded nodes contribute `criticality × 0.5`; failed nodes contribute `criticality × 1.0`.
- **Resilience score:** `100 × (1 - weighted impact / total criticality)`, clamped to 0–100.
- **Propagation depth:** maximum directed dependency distance from an initial failure to an impacted node.

These are deterministic calculations, not machine-learning predictions or live infrastructure monitoring. The current engine does not model recovery transitions.

## What-if isolation

Baseline and intervention scenarios use the same saved network snapshot. Component hardening increases a target node's vulnerability threshold in an isolated copy. Dependency isolation removes one selected edge from an isolated copy. The original network remains unchanged.
