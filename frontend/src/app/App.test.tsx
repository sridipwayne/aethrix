import { render, screen } from "@testing-library/react";
import { vi } from "vitest";
import App from "./App";

vi.mock("../services/api", () => ({ dashboardApi: { summary: vi.fn().mockResolvedValue({ data_source: "demonstration", total_nodes: 128, healthy_nodes: 109, degraded_nodes: 14, failed_nodes: 5, network_health: 84.6 }), activity: vi.fn().mockResolvedValue({ data_source: "demonstration", events: [] }) }, simulationApi: { exampleNetwork: vi.fn().mockResolvedValue({ nodes: [], edges: [] }), run: vi.fn() }, networkApi: { get: vi.fn().mockResolvedValue({ nodes: [], edges: [] }), createNode: vi.fn(), updateNode: vi.fn(), deleteNode: vi.fn(), createEdge: vi.fn(), deleteEdge: vi.fn() } }));

test("renders the AETHRIX command centre", async () => {
  render(<App />);
  expect(screen.getByText("Command centre")).toBeInTheDocument();
  expect(await screen.findByText("128")).toBeInTheDocument();
  expect(screen.getByText("Infrastructure Designer")).toBeInTheDocument();
});
