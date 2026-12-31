export type NodeStatus = "healthy" | "degraded" | "failed";
export interface InfrastructureNode { id: string; name: string; category: string; criticality: number; vulnerability_threshold: number; status: NodeStatus; metadata: Record<string, unknown>; }
export type InfrastructureNodeUpdate = Partial<Omit<InfrastructureNode, "id">>;
export interface DependencyEdge { source: string; target: string; dependency_strength: number; dependency_type?: string | null; }
export interface NetworkDefinition { nodes: InfrastructureNode[]; edges: DependencyEdge[]; }
export interface SimulationEvent { event_id: string; round_number: number; node_id: string; node_name: string; previous_status: NodeStatus; new_status: NodeStatus; event_type: string; reason: string; failed_dependency_ratio: number; }
export interface SimulationResult { simulation_id: string; initial_failures: string[]; final_node_statuses: Array<{ node_id: string; node_name: string; status: NodeStatus }>; events: SimulationEvent[]; impact: { total_nodes: number; healthy_nodes: number; degraded_nodes: number; failed_nodes: number; impacted_nodes: number; impacted_percentage: number; maximum_propagation_depth: number; initial_failure_count: number; criticality_weighted_impact: number; resilience_score: number }; propagation_depth: number; status: string; }
export interface SimulationHistoryItem { simulation_id: string; initial_failures: string[]; status: string; event_count: number; affected_nodes: number; resilience_score: number; }
