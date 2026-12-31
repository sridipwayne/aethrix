import type { ActivityResponse, DashboardSummary } from "../types/dashboard";
const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
async function get<T>(path: string): Promise<T> { const response = await fetch(`${API_URL}${path}`); if (!response.ok) throw new Error(`AETHRIX API returned ${response.status}`); return response.json() as Promise<T>; }
export const dashboardApi = { summary: () => get<DashboardSummary>("/dashboard/summary"), activity: () => get<ActivityResponse>("/dashboard/activity") };
