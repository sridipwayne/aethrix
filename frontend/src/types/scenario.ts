import type { NetworkDefinition, SimulationResult } from "./simulation";

export type InterventionType = "component_hardening" | "dependency_isolation";
export interface Intervention { id: string; name: string; intervention_type: InterventionType; target_node_id?: string | null; source_node_id?: string | null; dependency_target_id?: string | null; threshold_increase?: number | null; description: string; }
export interface Scenario { scenario_id: string; name: string; description: string; network: NetworkDefinition; initial_failure_node_ids: string[]; interventions: Intervention[]; created_at: string; updated_at: string; executions: ExecutionSummary[]; }
export interface ExecutionSummary { execution_id: string; variant: "baseline" | "intervention"; created_at: string; simulation_id: string; event_count: number; impacted_nodes: number; resilience_score: number; }
export interface ScenarioExecution { execution_id: string; scenario_id: string; variant: "baseline" | "intervention"; created_at: string; interventions_applied: Intervention[]; simulation: SimulationResult; }
export interface ComparisonMetric { baseline: number; intervention: number; delta: number; percent_delta: number | null; }
export interface ScenarioComparison { baseline_execution_id: string; intervention_execution_id: string; improved: boolean; metrics: Record<string, ComparisonMetric>; }
