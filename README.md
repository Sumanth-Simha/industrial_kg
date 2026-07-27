# Industrial_KG

This workspace builds an industrial predictive maintenance knowledge graph from the datasets described in `documentation/onotology.md` and `job.md`.

## What is included

- A Python ETL package under `etl/`
- Standardized CSV outputs written to `data/processed/`
- Graph-ready CSV exports written to `data/graph/`
- Source-specific loaders for AI4I and C-MAPSS
- Document-based starter extraction for work orders, incidents, inspections, manuals, SOPs, and spare parts

## Run

Use the bundled virtual environment Python executable:

```powershell
.\kg\Scripts\python.exe run_pipeline.py
```

Or import and call the package entrypoint:

```python
from etl import build_processed_data
build_processed_data()
```

## Run the app

To start the backend and frontend together on Windows, run:

```powershell
.\start-dev.cmd
```

This launches the backend on `http://127.0.0.1:8000` and the frontend on `http://127.0.0.1:5173`.

## Outputs

The pipeline writes these files into `data/processed/`:

- machines.csv
- components.csv
- sensors.csv
- sensor_readings.csv
- faults.csv
- failure_modes.csv
- maintenance_actions.csv
- work_orders.csv
- spare_parts.csv
- sops.csv
- manuals.csv
- technicians.csv
- manufacturers.csv
- locations.csv
- operating_conditions.csv
- incidents.csv
- inspections.csv
- document_index.csv
- relationships.csv

Graph exports are written under `data/graph/` in `nodes/`, `edges/`, and `manifest.json`.
