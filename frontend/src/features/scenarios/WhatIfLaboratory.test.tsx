import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import WhatIfLaboratory from "./WhatIfLaboratory";

vi.mock("recharts", () => ({ Bar: () => null, BarChart: ({ children }: { children: unknown }) => <div>{children}</div>, CartesianGrid: () => null, Legend: () => null, ResponsiveContainer: ({ children }: { children: unknown }) => <div>{children}</div>, Tooltip: () => null, XAxis: () => null, YAxis: () => null }));
vi.mock("../../services/api", () => ({ networkApi: { get: vi.fn().mockResolvedValue({ nodes: [{ id: "source", name: "Source", category: "Power", criticality: 10, vulnerability_threshold: 0.5, status: "healthy", metadata: {} }], edges: [] }) }, scenarioApi: { list: vi.fn().mockResolvedValue({ scenarios: [] }), create: vi.fn().mockResolvedValue({ scenario_id: "scenario-test", name: "Test", description: "", network: { nodes: [], edges: [] }, initial_failure_node_ids: ["source"], interventions: [], created_at: "2026-01-01", updated_at: "2026-01-01", executions: [] }), update: vi.fn(), run: vi.fn(), compare: vi.fn(), executions: vi.fn(), duplicate: vi.fn(), remove: vi.fn() } }));

test("renders scenario workspace and intervention controls", async () => {
  render(<WhatIfLaboratory />);
  expect(screen.getByText("Resilience experiments")).toBeInTheDocument();
  await waitFor(() => expect(screen.getByText("Source")).toBeInTheDocument());
  expect(screen.getByText("Protective interventions")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /Add intervention/ }));
  expect(screen.getByText("Component hardening")).toBeInTheDocument();
});
