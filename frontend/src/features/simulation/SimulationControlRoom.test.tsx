import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import SimulationControlRoom from "./SimulationControlRoom";

const network = { nodes: [{ id: "source", name: "Source", category: "Power", criticality: 10, vulnerability_threshold: 0.5, status: "healthy", metadata: {} }], edges: [] };
const result = { simulation_id: "sim-test", initial_failures: ["source"], final_node_statuses: [{ node_id: "source", node_name: "Source", status: "failed" }], events: [{ event_id: "event-0001", round_number: 0, node_id: "source", node_name: "Source", previous_status: "healthy", new_status: "failed", event_type: "initial_failure", reason: "Initial failure injected by operator.", failed_dependency_ratio: 0 }], impact: { total_nodes: 1, healthy_nodes: 0, degraded_nodes: 0, failed_nodes: 1, impacted_nodes: 1, impacted_percentage: 100, maximum_propagation_depth: 0, initial_failure_count: 1, criticality_weighted_impact: 10, resilience_score: 0 }, propagation_depth: 0, status: "completed" };

vi.mock("cytoscape", () => ({ default: vi.fn(() => ({ on: vi.fn(), destroy: vi.fn(), fit: vi.fn(), zoom: vi.fn(() => 1), layout: vi.fn(() => ({ run: vi.fn() })) })) }));
vi.mock("../../services/api", () => ({ networkApi: { get: vi.fn().mockResolvedValue(network) }, simulationApi: { run: vi.fn().mockResolvedValue(result) } }));

test("starts playback from actual simulation response", async () => {
  render(<SimulationControlRoom />);
  await waitFor(() => expect(screen.getByText(/Current designer network/)).toBeInTheDocument());
  fireEvent.click(screen.getByRole("button", { name: /Start simulation/ }));
  expect(await screen.findByText("Initial failure injected by operator.")).toBeInTheDocument();
  expect(screen.getByText("100.0%")).toBeInTheDocument();
});
