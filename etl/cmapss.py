from __future__ import annotations

from pathlib import Path

import pandas as pd

from .schema import empty_entity_frame
from .utils import RAW_DATA, slugify

CMAPSS_FOLDER = RAW_DATA / "sensors" / "cmapss"

COLUMNS = [
    "unit",
    "cycle",
    "op_setting_1",
    "op_setting_2",
    "op_setting_3",
] + [f"s{i}" for i in range(1, 22)]


def _machine_component_id(machine_id: str) -> str:
    return f"{machine_id}-engine-core"


def _machine_sensor_id(machine_id: str) -> str:
    return f"{machine_id}-health-sensor"


def load_cmapss_measurements(file_path: Path) -> pd.DataFrame:
    if not file_path.exists():
        return pd.DataFrame()

    frame = pd.read_csv(file_path, sep=r"\s+", header=None, engine="python")
    frame.columns = COLUMNS[: len(frame.columns)]
    return frame


def load_cmapss_rul(file_path: Path) -> pd.DataFrame:
    if not file_path.exists():
        return pd.DataFrame()

    frame = pd.read_csv(file_path, sep=r"\s+", header=None, engine="python")
    frame.columns = ["remaining_useful_life"]
    frame.insert(0, "unit", range(1, len(frame) + 1))
    return frame


def build_cmapss_entities(source_folder: Path | None = None) -> dict[str, pd.DataFrame]:
    folder = source_folder or CMAPSS_FOLDER

    outputs = {
        "machines": empty_entity_frame("machines"),
        "sensor_readings": empty_entity_frame("sensor_readings"),
        "operating_conditions": empty_entity_frame("operating_conditions"),
    }

    if not folder.exists():
        return outputs

    machine_rows = []
    component_rows = []
    sensor_rows = []
    reading_rows = []
    operating_rows = []

    for measurement_file in sorted(folder.glob("train_FD*.txt")):
        measurements = load_cmapss_measurements(measurement_file)
        if measurements.empty:
            continue

        source_label = str(measurement_file)
        dataset_label = slugify(measurement_file.stem)
        max_cycles = measurements.groupby("unit", as_index=False)["cycle"].max().rename(columns={"cycle": "max_cycle"})
        measurements = measurements.merge(max_cycles, on="unit", how="left")

        for unit_number, unit_frame in measurements.groupby("unit"):
            machine_id = f"{dataset_label}-machine-{int(unit_number):03d}"
            component_id = _machine_component_id(machine_id)
            sensor_id = _machine_sensor_id(machine_id)
            machine_rows.append(
                {
                    "machine_id": machine_id,
                    "machine_name": f"C-MAPSS Unit {int(unit_number)}",
                    "machine_type": "Jet Engine",
                    "manufacturer": "NASA",
                    "model": dataset_label.upper(),
                    "installation_date": None,
                    "criticality": 3,
                    "status": "Degrading",
                    "source_path": source_label,
                }
            )
            component_rows.append(
                {
                    "component_id": component_id,
                    "machine_id": machine_id,
                    "component_name": "Engine Core",
                    "component_type": "Engine",
                    "expected_life_hours": None,
                    "source_path": source_label,
                }
            )
            sensor_rows.append(
                {
                    "sensor_id": sensor_id,
                    "component_id": component_id,
                    "sensor_name": "Engine Health Sensor",
                    "sensor_type": "vibration",
                    "unit": "arbitrary",
                    "sampling_rate": None,
                    "source_path": source_label,
                }
            )

            for _, row in unit_frame.iterrows():
                cycle = int(row["cycle"])
                reading_rows.append(
                    {
                        "reading_id": f"{machine_id}-cycle-{cycle:04d}",
                        "sensor_id": sensor_id,
                        "machine_id": machine_id,
                        "timestamp": None,
                        "cycle": cycle,
                        "sensor_value": float(row.get("s1", 0.0) or 0.0),
                        "operating_setting": float(row.get("op_setting_1", 0.0) or 0.0),
                        "remaining_useful_life": int(row["max_cycle"] - cycle),
                        "source_path": source_label,
                    }
                )

                operating_rows.append(
                    {
                        "operating_condition_id": f"{machine_id}-op-{cycle:04d}",
                        "machine_id": machine_id,
                        "load": float(row.get("op_setting_1", 0.0) or 0.0),
                        "rpm": float(row.get("op_setting_2", 0.0) or 0.0),
                        "ambient_temperature": float(row.get("op_setting_3", 0.0) or 0.0),
                        "humidity": None,
                        "production_rate": None,
                        "source_path": source_label,
                    }
                )

    outputs["machines"] = pd.DataFrame(machine_rows).drop_duplicates().reset_index(drop=True)
    outputs["components"] = pd.DataFrame(component_rows).drop_duplicates().reset_index(drop=True)
    outputs["sensors"] = pd.DataFrame(sensor_rows).drop_duplicates().reset_index(drop=True)
    outputs["sensor_readings"] = pd.DataFrame(reading_rows).reset_index(drop=True)
    outputs["operating_conditions"] = pd.DataFrame(operating_rows).reset_index(drop=True)

    return outputs
