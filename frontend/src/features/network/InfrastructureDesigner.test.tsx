import { render, screen, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import InfrastructureDesigner from "./InfrastructureDesigner";

vi.mock("cytoscape", () => ({ default: vi.fn(() => ({ on: vi.fn(), destroy: vi.fn(), fit: vi.fn(), zoom: vi.fn(() => 1), layout: vi.fn(() => ({ run: vi.fn() })) })) }));
vi.mock("../../services/api", () => ({ networkApi: { get: vi.fn().mockResolvedValue({ nodes: [{ id: "power", name: "Power", category: "Power", criticality: 10, vulnerability_threshold: 0.5, status: "healthy", metadata: {} }], edges: [] }), createNode: vi.fn(), updateNode: vi.fn(), deleteNode: vi.fn(), createEdge: vi.fn(), deleteEdge: vi.fn() } }));

test("loads the infrastructure designer network", async () => {
  render(<InfrastructureDesigner />);
  expect(screen.getByText("Network topology")).toBeInTheDocument();
  await waitFor(() => expect(screen.getByText("1 nodes · 0 edges")).toBeInTheDocument());
  expect(screen.getByText("Add component")).toBeInTheDocument();
});
