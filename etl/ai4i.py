from __future__ import annotations

from pathlib import Path

import pandas as pd

from .schema import empty_entity_frame
from .utils import RAW_DATA, load_csv, slugify

AI4I_FOLDER = RAW_DATA / "maintainance" / "ai4i_2020"
AI4I_FILE = AI4I_FOLDER / "ai4i2020.csv"

FAILURE_FLAGS = {
    "TWF": "Tool Wear Failure",
    "HDF": "Heat Dissipation Failure",
    "PWF": "Power Failure",
    "OSF": "Overstrain Failure",
    "RNF": "Random Failure",
}

FAILURE_SEVERITY = {
    "Tool Wear Failure": 2,
    "Heat Dissipation Failure": 4,
    "Power Failure": 5,
    "Overstrain Failure": 4,
    "Random Failure": 1,
}

TYPE_ENCODING = {
    "L": 1.0,
    "M": 2.0,
    "H": 3.0,
}

SENSOR_COLUMNS = [
    ("air_temperature_k", "Air temperature [K]", "temperature", "K"),
    ("process_temperature_k", "Process temperature [K]", "temperature", "K"),
    ("rotational_speed_rpm", "Rotational speed [rpm]", "speed", "rpm"),
    ("torque_nm", "Torque [Nm]", "torque", "Nm"),
    ("tool_wear_min", "Tool wear [min]", "wear", "min"),
]

AI4I_COMPONENTS = [
    ("ai4i-component-air-system", "Air Supply System", "Pneumatic"),
    ("ai4i-component-thermal-system", "Thermal System", "Thermal"),
    ("ai4i-component-drive-system", "Drive System", "Mechanical"),
    ("ai4i-component-load-system", "Load System", "Mechanical"),
    ("ai4i-component-tooling", "Tooling Assembly", "Tooling"),
]

AI4I_SENSORS = [
    ("ai4i-sensor-air-temperature", "ai4i-component-thermal-system", "Air Temperature Sensor", "temperature", "K"),
    ("ai4i-sensor-process-temperature", "ai4i-component-thermal-system", "Process Temperature Sensor", "temperature", "K"),
    ("ai4i-sensor-rotational-speed", "ai4i-component-drive-system", "Rotational Speed Sensor", "speed", "rpm"),
    ("ai4i-sensor-torque", "ai4i-component-load-system", "Torque Sensor", "torque", "Nm"),
    ("ai4i-sensor-tool-wear", "ai4i-component-tooling", "Tool Wear Sensor", "wear", "min"),
]


def load_ai4i_source(source_path: Path | None = None) -> pd.DataFrame:
    path = source_path or AI4I_FILE
    if not path.exists():
        return pd.DataFrame()

    return load_csv(path)


def build_ai4i_entities(source_path: Path | None = None) -> dict[str, pd.DataFrame]:
    raw = load_ai4i_source(source_path)

    outputs = {
        "machines": empty_entity_frame("machines"),
        "components": empty_entity_frame("components"),
        "sensors": empty_entity_frame("sensors"),
        "sensor_readings": empty_entity_frame("sensor_readings"),
        "faults": empty_entity_frame("faults"),
        "failure_modes": empty_entity_frame("failure_modes"),
        "maintenance_actions": empty_entity_frame("maintenance_actions"),
        "operating_conditions": empty_entity_frame("operating_conditions"),
    }

    if raw.empty:
        return outputs

    source_label = str(source_path or AI4I_FILE)
    machine_id = "ai4i-machine-001"

    outputs["machines"] = pd.DataFrame(
        [
            {
                "machine_id": machine_id,
                "machine_name": "AI4I Production Machine",
                "machine_type": "Manufacturing Equipment",
                "manufacturer": "Unknown",
                "model": "AI4I-2020",
                "installation_date": None,
                "criticality": 3,
                "status": "Unknown",
                "source_path": source_label,
            }
        ]
    )

    component_rows = [
        {
            "component_id": component_id,
            "machine_id": machine_id,
            "component_name": component_name,
            "component_type": component_type,
            "expected_life_hours": None,
            "source_path": source_label,
        }
        for component_id, component_name, component_type in AI4I_COMPONENTS
    ]

    sensor_rows = [
        {
            "sensor_id": sensor_id,
            "component_id": component_id,
            "sensor_name": sensor_name,
            "sensor_type": sensor_type,
            "unit": unit,
            "sampling_rate": None,
            "source_path": source_label,
        }
        for sensor_id, component_id, sensor_name, sensor_type, unit in AI4I_SENSORS
    ]

    reading_rows = []
    operating_rows = []
    fault_rows = []
    failure_rows = []
    maintenance_rows = []

    for index, row in raw.reset_index(drop=True).iterrows():
        reading_id = f"ai4i-reading-{index + 1:06d}"
        operating_condition_id = f"ai4i-operating-{index + 1:06d}"
        failure_labels = [label for flag, label in FAILURE_FLAGS.items() if int(row.get(flag, 0) or 0) == 1]
        has_failure = bool(failure_labels)
        product_type = str(row.get("Type", "")).strip().upper()

        reading_rows.append(
            {
                "reading_id": reading_id,
                "sensor_id": "ai4i-sensor-torque",
                "machine_id": machine_id,
                "timestamp": None,
                "cycle": int(row.get("UDI", index + 1) or index + 1),
                "sensor_value": float(row.get("Torque [Nm]", 0.0) or 0.0),
                "operating_setting": TYPE_ENCODING.get(product_type, None),
                "remaining_useful_life": None,
                "source_path": source_label,
            }
        )

        operating_rows.append(
            {
                "operating_condition_id": operating_condition_id,
                "machine_id": machine_id,
                "load": float(row.get("Torque [Nm]", 0.0) or 0.0),
                "rpm": float(row.get("Rotational speed [rpm]", 0.0) or 0.0),
                "ambient_temperature": float(row.get("Air temperature [K]", 0.0) or 0.0),
                "humidity": None,
                "production_rate": None,
                "source_path": source_label,
            }
        )

        for flag_label in failure_labels:
            fault_id = f"ai4i-fault-{slugify(flag_label)}-{index + 1:06d}"
            failure_id = f"ai4i-failure-{slugify(flag_label)}-{index + 1:06d}"
            fault_rows.append(
                {
                    "fault_id": fault_id,
                    "reading_id": reading_id,
                    "fault_name": flag_label,
                    "severity": FAILURE_SEVERITY.get(flag_label, 1),
                    "description": f"Failure flag detected in AI4I row {index + 1}.",
                    "source_path": source_label,
                }
            )
            failure_rows.append(
                {
                    "failure_id": failure_id,
                    "fault_id": fault_id,
                    "failure_name": flag_label,
                    "failure_category": "Detected Failure",
                    "severity": FAILURE_SEVERITY.get(flag_label, 1),
                    "failure_probability": 1.0 if has_failure else 0.0,
                    "source_path": source_label,
                }
            )
            maintenance_rows.append(
                {
                    "maintenance_id": f"ai4i-maintenance-{slugify(flag_label)}-{index + 1:06d}",
                    "failure_id": failure_id,
                    "maintenance_type": f"Address {flag_label}",
                    "estimated_duration": None,
                    "maintenance_level": "Corrective",
                    "cost": None,
                    "source_path": source_label,
                }
            )

    outputs["components"] = pd.DataFrame(component_rows).drop_duplicates().reset_index(drop=True)
    outputs["sensors"] = pd.DataFrame(sensor_rows).drop_duplicates().reset_index(drop=True)
    outputs["sensor_readings"] = pd.DataFrame(reading_rows)
    outputs["faults"] = pd.DataFrame(fault_rows).drop_duplicates().reset_index(drop=True)
    outputs["failure_modes"] = pd.DataFrame(failure_rows).drop_duplicates().reset_index(drop=True)
    outputs["maintenance_actions"] = pd.DataFrame(maintenance_rows).drop_duplicates().reset_index(drop=True)
    outputs["operating_conditions"] = pd.DataFrame(operating_rows)

    return outputs
