from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .merge_data import build_processed_data
from .utils import PROJECT_ROOT, save_graph_dataframe

NODE_ENTITY_CONFIG = {
    "machines": ("machine_id", "Machine"),
    "components": ("component_id", "Component"),
    "sensors": ("sensor_id", "Sensor"),
    "sensor_readings": ("reading_id", "SensorReading"),
    "faults": ("fault_id", "Fault"),
    "failure_modes": ("failure_id", "FailureMode"),
    "maintenance_actions": ("maintenance_id", "MaintenanceAction"),
    "work_orders": ("work_order_id", "WorkOrder"),
    "spare_parts": ("part_id", "SparePart"),
    "sops": ("sop_id", "SOP"),
    "manuals": ("manual_id", "Manual"),
    "technicians": ("technician_id", "Technician"),
    "manufacturers": ("manufacturer_id", "Manufacturer"),
    "locations": ("location_id", "Location"),
    "operating_conditions": ("operating_condition_id", "OperatingCondition"),
    "incidents": ("incident_id", "Incident"),
    "inspections": ("inspection_id", "Inspection"),
}


def _export_nodes(outputs: dict[str, pd.DataFrame]) -> list[dict]:
    exported: list[dict] = []

    for entity_name, (id_column, label) in NODE_ENTITY_CONFIG.items():
        frame = outputs.get(entity_name, pd.DataFrame())
        if frame.empty or id_column not in frame.columns:
            continue

        node_frame = frame.copy()
        node_frame = node_frame.dropna(subset=[id_column])
        if node_frame.empty:
            continue

        node_frame.insert(0, "node_label", label)
        node_frame.rename(columns={id_column: "node_id"}, inplace=True)

        save_graph_dataframe(node_frame, f"nodes/{entity_name}.csv")
        exported.append({"entity": entity_name, "count": len(node_frame)})

    return exported


def _export_edges(outputs: dict[str, pd.DataFrame]) -> dict:
    relationships = outputs.get("relationships", pd.DataFrame())
    if relationships.empty:
        edge_frame = pd.DataFrame(
            columns=[
                "relationship_id",
                "source_entity",
                "source_id",
                "relationship_type",
                "target_entity",
                "target_id",
                "source_path",
            ]
        )
    else:
        edge_frame = relationships.copy()

    edge_frame = edge_frame.rename(
        columns={
            "source_id": "start_id",
            "target_id": "end_id",
            "source_entity": "start_label",
            "target_entity": "end_label",
            "relationship_type": "relationship_type",
        }
    )
    save_graph_dataframe(edge_frame, "edges/relationships.csv")

    return {"edge_file": "edges/relationships.csv", "count": len(edge_frame)}


def export_graph_data(outputs: dict[str, pd.DataFrame] | None = None, project_root: Path | None = None) -> dict:
    root = project_root or PROJECT_ROOT
    del root

    final_outputs = outputs or build_processed_data()
    node_summary = _export_nodes(final_outputs)
    edge_summary = _export_edges(final_outputs)

    manifest = {
        "nodes": node_summary,
        "edges": edge_summary,
    }

    manifest_path = PROJECT_ROOT / "data" / "graph" / "manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return manifest


if __name__ == "__main__":
    export_graph_data()
