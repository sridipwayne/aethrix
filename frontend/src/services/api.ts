import type { ActivityResponse, DashboardSummary } from "../types/dashboard";
import type { NetworkDefinition, SimulationResult } from "../types/simulation";
const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
async function get<T>(path: string): Promise<T> { const response = await fetch(`${API_URL}${path}`); if (!response.ok) throw new Error(`AETHRIX API returned ${response.status}`); return response.json() as Promise<T>; }
export const dashboardApi = { summary: () => get<DashboardSummary>("/dashboard/summary"), activity: () => get<ActivityResponse>("/dashboard/activity") };

async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!response.ok) { const detail = await response.json().catch(() => null) as { detail?: string } | null; throw new Error(detail?.detail ?? `AETHRIX API returned ${response.status}`); }
  return response.json() as Promise<T>;
}

export const simulationApi = {
  exampleNetwork: () => get<NetworkDefinition>("/simulations/example-network"),
  run: (network: NetworkDefinition, initialFailureNodeIds: string[]) => post<SimulationResult>("/simulations/run", { ...network, initial_failure_node_ids: initialFailureNodeIds }),
};
