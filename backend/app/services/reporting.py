"""Reproducible report and analytics builders over stored AETHRIX results."""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Any

import networkx as nx
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.app.engine.graph_builder import build_graph
from backend.app.schemas.network import NetworkDefinition
from backend.app.schemas.scenario import ScenarioComparisonResponse, ScenarioExecutionResponse
from backend.app.schemas.simulation import SimulationResponse


def network_analytics(network: NetworkDefinition) -> dict[str, Any]:
    graph = build_graph(network)
    categories: dict[str, int] = {}
    statuses: dict[str, int] = {}
    for node in network.nodes:
        categories[node.category.value] = categories.get(node.category.value, 0) + 1
        statuses[node.status.value] = statuses.get(node.status.value, 0) + 1
    degree = nx.degree_centrality(graph)
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    ranked = sorted(({"node_id": node_id, "degree_centrality": round(degree[node_id], 4), "betweenness_centrality": round(betweenness[node_id], 4)} for node_id in graph), key=lambda item: (-item["betweenness_centrality"], -item["degree_centrality"], item["node_id"]))
    return {"total_nodes": graph.number_of_nodes(), "total_edges": graph.number_of_edges(), "category_distribution": categories, "status_distribution": statuses, "is_connected": nx.is_weakly_connected(graph) if graph else True, "critical_components": sorted((node.id for node in network.nodes if node.criticality >= 8)), "centrality": ranked}


def simulation_analytics(result: SimulationResponse, network: NetworkDefinition | None = None) -> dict[str, Any]:
    statuses = {item.node_id: item.status.value for item in result.final_node_statuses}
    failed = [node_id for node_id, status in statuses.items() if status == "failed"]
    degraded = [node_id for node_id, status in statuses.items() if status == "degraded"]
    critical = {node.id for node in (network.nodes if network else []) if node.criticality >= 8}
    events_by_type: dict[str, int] = {}
    for event in result.events:
        events_by_type[event.event_type] = events_by_type.get(event.event_type, 0) + 1
    return {"simulation_id": result.simulation_id, "propagation_depth": result.propagation_depth, "affected_percentage": result.impact.impacted_percentage, "failed_components": failed, "degraded_components": degraded, "failure_event_distribution": events_by_type, "critical_affected_components": sorted(critical.intersection(statuses)), "metrics": result.impact.model_dump(mode="json")}


def simulation_csv(result: SimulationResponse) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["record_type", "simulation_id", "node_id", "node_name", "round_number", "previous_status", "new_status", "event_type", "reason", "failed_dependency_ratio", "value"])
    for event in result.events:
        writer.writerow(["event", result.simulation_id, event.node_id, event.node_name, event.round_number, event.previous_status.value, event.new_status.value, event.event_type, event.reason, event.failed_dependency_ratio, ""])
    for key, value in result.impact.model_dump(mode="json").items():
        writer.writerow(["metric", result.simulation_id, "", "", "", "", "", "", "", "", key + "=" + str(value)])
    return output.getvalue().encode("utf-8-sig")


def comparison_csv(comparison: ScenarioComparisonResponse) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["metric", "baseline", "intervention", "delta", "percent_delta"])
    for name, metric in comparison.metrics.items():
        writer.writerow([name, metric.baseline, metric.intervention, metric.delta, metric.percent_delta if metric.percent_delta is not None else ""])
    return output.getvalue().encode("utf-8-sig")


def simulation_pdf(result: SimulationResponse, network: NetworkDefinition | None = None) -> bytes:
    output = io.BytesIO()
    document = SimpleDocTemplate(output, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=48, bottomMargin=42)
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#123047")
    story: list[Any] = [Paragraph("AETHRIX", styles["Title"]), Paragraph("ENGINEERED FOR SYSTEM RESILIENCE", styles["Heading3"]), Spacer(1, 0.18 * inch), Paragraph("Simulation impact report", styles["Heading1"]), Paragraph(f"Report ID: report-{result.simulation_id} · Generated: {datetime.now(timezone.utc).isoformat()}", styles["Normal"]), Spacer(1, 0.2 * inch)]
    story.append(Paragraph("Executive summary", styles["Heading2"]))
    impact = result.impact
    summary = [["Simulation", result.simulation_id], ["Status", result.status], ["Initial failures", ", ".join(result.initial_failures) or "None"], ["Components", str(impact.total_nodes)], ["Affected", f"{impact.impacted_nodes} ({impact.impacted_percentage:.1f}%)"], ["Failed / degraded", f"{impact.failed_nodes} / {impact.degraded_nodes}"], ["Propagation depth", str(result.propagation_depth)], ["Resilience score", f"{impact.resilience_score:.1f}"]]
    table = Table(summary, colWidths=[1.7 * inch, 4.8 * inch]); table.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e8f2f6")), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#aac1cc")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")]))
    story.extend([table, Spacer(1, 0.22 * inch), Paragraph("Event timeline", styles["Heading2"])])
    rows = [["Round", "Component", "Transition", "Reason"]] + [[str(event.round_number), event.node_name, f"{event.previous_status.value} → {event.new_status.value}", event.reason] for event in result.events]
    if len(rows) == 1: rows.append(["—", "No events", "—", "The stored execution produced no propagation events."])
    event_table = Table(rows, repeatRows=1, colWidths=[0.55 * inch, 1.4 * inch, 1.5 * inch, 3.05 * inch]); event_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123047")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#c2d2d9")), ("FONTSIZE", (0, 0), (-1, -1), 8), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(event_table)
    story.extend([Spacer(1, 0.2 * inch), Paragraph("Methodology and limitations", styles["Heading2"]), Paragraph("AETHRIX replays the persisted deterministic NetworkX execution. Dependency failure ratios are evaluated in rounds; a node degrades below its vulnerability threshold and fails at or above it. This report contains no predictive or fabricated values. Recovery is not modeled by the current engine, and process-local stores are cleared when the API process stops.", styles["BodyText"])])
    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output.getvalue()


def comparison_pdf(comparison: ScenarioComparisonResponse) -> bytes:
    output = io.BytesIO()
    document = SimpleDocTemplate(output, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=48, bottomMargin=42)
    styles = getSampleStyleSheet(); styles["Title"].textColor = colors.HexColor("#123047")
    story: list[Any] = [Paragraph("AETHRIX", styles["Title"]), Paragraph("Scenario comparison report", styles["Heading1"]), Paragraph(f"Baseline: {comparison.baseline_execution_id} · Intervention: {comparison.intervention_execution_id}", styles["Normal"]), Spacer(1, 0.2 * inch), Paragraph("Measured outcomes", styles["Heading2"])]
    rows = [["Metric", "Baseline", "Intervention", "Delta", "% delta"]] + [[name, f"{metric.baseline:.2f}", f"{metric.intervention:.2f}", f"{metric.delta:+.2f}", "—" if metric.percent_delta is None else f"{metric.percent_delta:+.1f}%"] for name, metric in comparison.metrics.items()]
    table = Table(rows, repeatRows=1, colWidths=[2.1 * inch, 1.05 * inch, 1.05 * inch, 1.0 * inch, 1.0 * inch]); table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123047")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#c2d2d9")), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    story.extend([table, Spacer(1, 0.2 * inch), Paragraph("Interpretation", styles["Heading2"]), Paragraph("The comparison is derived only from the two stored execution snapshots. Improvement means failed and degraded counts did not increase and resilience score improved, with at least one strict improvement. It is not an AI prediction or a guarantee of real-world performance.", styles["BodyText"])])
    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output.getvalue()


def _footer(canvas: Any, document: Any) -> None:
    canvas.saveState(); canvas.setFont("Helvetica", 8); canvas.setFillColor(colors.HexColor("#5a7483")); canvas.drawString(42, 24, "AETHRIX · ENGINEERED FOR SYSTEM RESILIENCE"); canvas.drawRightString(A4[0] - 42, 24, f"Page {document.page}"); canvas.restoreState()
