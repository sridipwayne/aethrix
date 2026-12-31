export type Severity = "info" | "warning" | "critical";
export interface DashboardSummary { data_source: "demonstration"; total_nodes: number; healthy_nodes: number; degraded_nodes: number; failed_nodes: number; network_health: number; }
export interface ActivityEvent { id: string; timestamp: string; title: string; detail: string; severity: Severity; }
export interface ActivityResponse { data_source: "demonstration"; events: ActivityEvent[]; }
