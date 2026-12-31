import type { ActivityResponse, DashboardSummary } from "../types/dashboard";
import type { InfrastructureNodeUpdate, NetworkDefinition, SimulationResult } from "../types/simulation";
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
  run: (network: NetworkDefinition, initialFailureNodeIds: string[]) => post<SimulationResult>("/simulations", { ...network, initial_failure_node_ids: initialFailureNodeIds }),
  get: (simulationId: string) => get<SimulationResult>(`/simulations/${encodeURIComponent(simulationId)}`),
  events: (simulationId: string) => get<SimulationResult["events"]>(`/simulations/${encodeURIComponent(simulationId)}/events`),
};

export const networkApi = {
  get: () => get<NetworkDefinition>("/network"),
  createNode: (node: NetworkDefinition["nodes"][number]) => post<NetworkDefinition["nodes"][number]>("/network/nodes", node),
  updateNode: (nodeId: string, node: InfrastructureNodeUpdate) => put<NetworkDefinition["nodes"][number]>(`/network/nodes/${encodeURIComponent(nodeId)}`, node),
  deleteNode: (nodeId: string) => request<void>(`/network/nodes/${encodeURIComponent(nodeId)}`, "DELETE"),
  createEdge: (edge: NetworkDefinition["edges"][number]) => post<NetworkDefinition["edges"][number]>("/network/edges", edge),
  deleteEdge: (source: string, target: string) => request<void>(`/network/edges/${encodeURIComponent(source)}/${encodeURIComponent(target)}`, "DELETE"),
};

async function put<T>(path: string, body: unknown): Promise<T> { return request<T>(path, "PUT", body); }
async function request<T>(path: string, method: string, body?: unknown): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { method, headers: body ? { "Content-Type": "application/json" } : undefined, body: body ? JSON.stringify(body) : undefined });
  if (!response.ok) { const detail = await response.json().catch(() => null) as { detail?: string } | null; throw new Error(detail?.detail ?? `AETHRIX API returned ${response.status}`); }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
