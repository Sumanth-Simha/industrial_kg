from __future__ import annotations

from pathlib import Path
import re

import pandas as pd

from .schema import empty_entity_frame
from .utils import RAW_DATA, extract_docx_text, read_text, slugify

DOCUMENT_TARGETS = {
    "manuals": "manuals",
    "sops": "sops",
    "work_orders": "work_orders",
    "incidents": "incidents",
    "inspections": "inspections",
    "spare_parts": "spare_parts",
    "equipments": "machines",
}

EQUIPMENT_MACHINE_CATALOG = {
    "P-101": {"machine_name": "Feed Centrifugal Pump", "machine_type": "Pump"},
    "P-102": {"machine_name": "Cooling Water Pump", "machine_type": "Pump"},
    "M-201": {"machine_name": "3-Phase Induction Motor", "machine_type": "Motor"},
    "PLC-01": {"machine_name": "S7-1200 PLC", "machine_type": "Control System"},
    "V-101": {"machine_name": "Control Valve", "machine_type": "Valve"},
    "HX-101": {"machine_name": "Heat Exchanger", "machine_type": "Heat Exchanger"},
    "C-101": {"machine_name": "Compressor", "machine_type": "Compressor"},
    "T-101": {"machine_name": "Tank", "machine_type": "Tank"},
}

MANUAL_FOLDER_MACHINE_MAP = {
    "compressor_manuals": "c-101",
    "motor_manuals": "m-201",
    "plc_manuals": "plc-01",
    "pump_manuals": "p-101",
    "electrical": "plc-01",
    "instrumentation": "plc-01",
    "valve_manuals": "v-101",
}

SOP_KEYWORD_MACHINE_MAP = (
    ("pump", "p-101"),
    ("motor", "m-201"),
    ("compressor", "c-101"),
    ("valve", "v-101"),
    ("plc", "plc-01"),
    ("shutdown", "plc-01"),
    ("lockout", "plc-01"),
)

EQUIPMENT_CODE_PATTERN = re.compile(r"\b([A-Z]+-\d+)\b")


def _add_machine(machine_rows: dict[str, dict], machine_code: str, source_path: str | None = None) -> str:
    machine_id = machine_code.strip().lower()
    details = EQUIPMENT_MACHINE_CATALOG.get(machine_code.upper(), {})

    if machine_id not in machine_rows:
        machine_rows[machine_id] = {
            "machine_id": machine_id,
            "machine_name": details.get("machine_name", machine_code.upper()),
            "machine_type": details.get("machine_type", "Process Equipment"),
            "manufacturer": None,
            "model": None,
            "installation_date": None,
            "criticality": 2,
            "status": "Unknown",
            "source_path": source_path,
        }

    return machine_id


def _infer_machine_id(document_type: str, folder_name: str, title: str, preview: str) -> str | None:
    equipment_match = EQUIPMENT_CODE_PATTERN.search(preview) if preview else None
    if equipment_match:
        return equipment_match.group(1).lower()

    if document_type == "manuals":
        mapped_machine = MANUAL_FOLDER_MACHINE_MAP.get(folder_name.lower())
        if mapped_machine:
            return mapped_machine

    if document_type == "sops":
        title_lower = title.lower()
        for keyword, machine_id in SOP_KEYWORD_MACHINE_MAP:
            if keyword in title_lower or keyword in preview.lower():
                return machine_id

    return None


def _extract_source_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return extract_docx_text(path)

    if path.suffix.lower() in {".txt", ".md"}:
        return read_text(path)

    return ""


def _document_rows_for_folder(folder: Path, document_type: str) -> list[dict]:
    rows: list[dict] = []

    if not folder.exists():
        return rows

    for source_file in sorted(folder.rglob("*")):
        if not source_file.is_file() or source_file.suffix.lower() not in {".docx", ".txt", ".md", ".csv", ".pdf"}:
            continue

        content = _extract_source_text(source_file)
        preview = content[:1000] if content else ""
        document_id = f"{document_type}-{slugify(source_file.stem)}"

        rows.append(
            {
                "document_id": document_id,
                "document_type": document_type,
                "title": source_file.stem,
                "machine_id": _infer_machine_id(document_type, source_file.parent.name, source_file.stem, preview),
                "source_path": str(source_file),
                "content_preview": preview,
            }
        )

    return rows


def build_document_entities(raw_root: Path | None = None) -> dict[str, pd.DataFrame]:
    root = raw_root or RAW_DATA

    outputs = {
        "manuals": empty_entity_frame("manuals"),
        "sops": empty_entity_frame("sops"),
        "work_orders": empty_entity_frame("work_orders"),
        "incidents": empty_entity_frame("incidents"),
        "inspections": empty_entity_frame("inspections"),
        "spare_parts": empty_entity_frame("spare_parts"),
        "document_index": empty_entity_frame("document_index"),
    }

    document_index_rows: list[dict] = []
    machine_rows: dict[str, dict] = {}

    for folder_name, document_type in DOCUMENT_TARGETS.items():
        folder = root / folder_name
        rows = _document_rows_for_folder(folder, document_type)
        document_index_rows.extend(rows)

        for row in rows:
            machine_id = row.get("machine_id")
            if machine_id:
                _add_machine(machine_rows, machine_id.upper(), row["source_path"])

        if document_type == "manuals":
            outputs["manuals"] = pd.DataFrame(
                [
                    {
                        "manual_id": row["document_id"],
                        "machine_id": row.get("machine_id"),
                        "title": row["title"],
                        "manufacturer": None,
                        "revision": None,
                        "language": None,
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )
        elif document_type == "sops":
            outputs["sops"] = pd.DataFrame(
                [
                    {
                        "sop_id": row["document_id"],
                        "machine_id": row.get("machine_id"),
                        "title": row["title"],
                        "version": None,
                        "department": None,
                        "revision_date": None,
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )
        elif document_type == "work_orders":
            outputs["work_orders"] = pd.DataFrame(
                [
                    {
                        "work_order_id": row["document_id"],
                        "machine_id": row.get("machine_id"),
                        "date": None,
                        "completion_date": None,
                        "priority": None,
                        "status": "Unknown",
                        "maintenance_cost": None,
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )
        elif document_type == "incidents":
            outputs["incidents"] = pd.DataFrame(
                [
                    {
                        "incident_id": row["document_id"],
                        "machine_id": row.get("machine_id"),
                        "date": None,
                        "severity": None,
                        "description": row["content_preview"],
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )
        elif document_type == "inspections":
            outputs["inspections"] = pd.DataFrame(
                [
                    {
                        "inspection_id": row["document_id"],
                        "machine_id": row.get("machine_id"),
                        "date": None,
                        "result": None,
                        "findings": row["content_preview"],
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )
        elif document_type == "spare_parts":
            outputs["spare_parts"] = pd.DataFrame(
                [
                    {
                        "part_id": row["document_id"],
                        "part_name": row["title"],
                        "quantity": None,
                        "supplier": None,
                        "unit_cost": None,
                        "source_path": row["source_path"],
                    }
                    for row in rows
                ]
            )

    outputs["document_index"] = pd.DataFrame(document_index_rows)
    outputs["machines"] = pd.DataFrame(machine_rows.values()).drop_duplicates().reset_index(drop=True)
    return outputs
