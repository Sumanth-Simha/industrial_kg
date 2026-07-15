from __future__ import annotations

from pathlib import Path

import pandas as pd

from .ai4i import build_ai4i_entities
from .cmapss import build_cmapss_entities
from .documents import build_document_entities
from .schema import ENTITY_COLUMNS, RELATIONSHIP_COLUMNS, empty_entity_frame
from .utils import PROJECT_ROOT, merge_frames, save_dataframe

STANDARD_OUTPUT_ORDER = [
    "machines",
    "components",
    "sensors",
    "sensor_readings",
    "faults",
    "failure_modes",
    "maintenance_actions",
    "work_orders",
    "spare_parts",
    "sops",
    "manuals",
    "technicians",
    "manufacturers",
    "locations",
    "operating_conditions",
    "incidents",
    "inspections",
    "document_index",
]


def _empty_outputs() -> dict[str, list[pd.DataFrame]]:
    return {name: [] for name in STANDARD_OUTPUT_ORDER}


def _append_outputs(store: dict[str, list[pd.DataFrame]], outputs: dict[str, pd.DataFrame]) -> None:
    for name, frame in outputs.items():
        if name not in store:
            store[name] = []
        store[name].append(frame)


def _finalize_outputs(store: dict[str, list[pd.DataFrame]]) -> dict[str, pd.DataFrame]:
    finalized: dict[str, pd.DataFrame] = {}
    for name in STANDARD_OUTPUT_ORDER:
        finalized[name] = merge_frames(store.get(name, []))
        if finalized[name].empty and name in ENTITY_COLUMNS:
            finalized[name] = empty_entity_frame(name)
    for name, frames in store.items():
        if name not in finalized:
            finalized[name] = merge_frames(frames)
    return finalized


def _relationship_rows(
    frame: pd.DataFrame,
    source_entity: str,
    source_id_column: str,
    relationship_type: str,
    target_entity: str,
    target_id_column: str,
    relationship_prefix: str,
    *,
    target_transform=None,
) -> list[dict]:
    if frame.empty or source_id_column not in frame.columns or target_id_column not in frame.columns:
        return []

    rows: list[dict] = []
    filtered = frame.dropna(subset=[source_id_column, target_id_column])

    for _, row in filtered.iterrows():
        target_id = row[target_id_column]
        if target_transform is not None:
            target_id = target_transform(target_id)

        if target_id is None:
            continue

        rows.append(
            {
                "relationship_id": f"{relationship_prefix}-{row[source_id_column]}",
                "source_entity": source_entity,
                "source_id": row[source_id_column],
                "relationship_type": relationship_type,
                "target_entity": target_entity,
                "target_id": target_id,
                "source_path": row.get("source_path"),
            }
        )

    return rows


def build_relationships(outputs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict] = []

    rows.extend(
        _relationship_rows(
            outputs.get("components", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_COMPONENT",
            "Component",
            "component_id",
            "rel-machine-component",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("sensors", pd.DataFrame()),
            "Component",
            "component_id",
            "HAS_SENSOR",
            "Sensor",
            "sensor_id",
            "rel-component-sensor",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("sensor_readings", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_SENSOR_READING",
            "SensorReading",
            "reading_id",
            "rel-machine-reading",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("sensor_readings", pd.DataFrame()),
            "Sensor",
            "sensor_id",
            "GENERATES",
            "SensorReading",
            "reading_id",
            "rel-sensor-reading",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("operating_conditions", pd.DataFrame()),
            "Machine",
            "machine_id",
            "OPERATES_UNDER",
            "OperatingCondition",
            "operating_condition_id",
            "rel-machine-operating",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("faults", pd.DataFrame()),
            "SensorReading",
            "reading_id",
            "DETECTED_FAULT",
            "Fault",
            "fault_id",
            "rel-reading-fault",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("failure_modes", pd.DataFrame()),
            "Fault",
            "fault_id",
            "CAUSED_BY",
            "FailureMode",
            "failure_id",
            "rel-fault-failure",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("maintenance_actions", pd.DataFrame()),
            "FailureMode",
            "failure_id",
            "REQUIRES_ACTION",
            "MaintenanceAction",
            "maintenance_id",
            "rel-failure-maintenance",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("work_orders", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_WORK_ORDER",
            "WorkOrder",
            "work_order_id",
            "rel-machine-workorder",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("incidents", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_INCIDENT",
            "Incident",
            "incident_id",
            "rel-machine-incident",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("inspections", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_INSPECTION",
            "Inspection",
            "inspection_id",
            "rel-machine-inspection",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("document_index", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_DOCUMENT",
            "Document",
            "document_id",
            "rel-machine-document",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("manuals", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_MANUAL",
            "Manual",
            "manual_id",
            "rel-machine-manual",
        )
    )
    rows.extend(
        _relationship_rows(
            outputs.get("sops", pd.DataFrame()),
            "Machine",
            "machine_id",
            "HAS_SOP",
            "SOP",
            "sop_id",
            "rel-machine-sop",
        )
    )

    if not outputs.get("machines", pd.DataFrame()).empty:
        rows.extend(
            _relationship_rows(
                outputs["machines"],
                "Machine",
                "machine_id",
                "MANUFACTURED_BY",
                "Manufacturer",
                "manufacturer",
                "rel-machine-manufacturer",
                target_transform=lambda value: f"manufacturer-{str(value).strip().lower().replace(' ', '-')}"
                if pd.notna(value) and str(value).strip()
                else None,
            )
        )

    if not rows:
        return pd.DataFrame(columns=RELATIONSHIP_COLUMNS)

    return pd.DataFrame(rows, columns=RELATIONSHIP_COLUMNS).drop_duplicates().reset_index(drop=True)


def build_processed_data(project_root: Path | None = None) -> dict[str, pd.DataFrame]:
    root = project_root or PROJECT_ROOT

    output_store = _empty_outputs()

    _append_outputs(output_store, build_ai4i_entities())
    _append_outputs(output_store, build_cmapss_entities())
    _append_outputs(output_store, build_document_entities())

    final_outputs = _finalize_outputs(output_store)

    manufacturer_rows = []
    if not final_outputs["machines"].empty and "manufacturer" in final_outputs["machines"].columns:
        for manufacturer_name in sorted({value for value in final_outputs["machines"]["manufacturer"].dropna().astype(str) if value.strip()}):
            manufacturer_rows.append(
                {
                    "manufacturer_id": f"manufacturer-{manufacturer_name.strip().lower().replace(' ', '-')}",
                    "name": manufacturer_name,
                    "country": None,
                    "website": None,
                    "source_path": None,
                }
            )

    if manufacturer_rows:
        final_outputs["manufacturers"] = pd.DataFrame(manufacturer_rows).drop_duplicates().reset_index(drop=True)

    relationships = build_relationships(final_outputs)
    final_outputs["relationships"] = relationships

    for name, frame in final_outputs.items():
        save_dataframe(frame, f"{name}.csv")

    return final_outputs


if __name__ == "__main__":
    build_processed_data()
