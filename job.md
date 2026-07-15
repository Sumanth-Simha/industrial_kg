# Industrial Knowledge Graph Project Roadmap (`JOB.md`)

## Project Overview

**Project Name:** Industrial Knowledge Graph for Predictive Maintenance

### Objective

Build an industrial Knowledge Graph capable of integrating heterogeneous maintenance data (sensor readings, equipment information, maintenance records, manuals, SOPs, incidents, inspections, and spare parts) into a unified graph that supports:

* Predictive Maintenance
* Root Cause Analysis
* Intelligent Search
* GraphRAG
* Natural Language Question Answering

---

# Current Project Structure

```text
Industrial_KG
│
├── data
│   │   raw.zip
│   │
│   ├── graph
│   ├── manufacturers
│   │       manufacturers.json
│   │
│   ├── processed
│   │
│   └── raw
│       ├── equipments
│       │       Equipment_Register.docx
│       │
│       ├── incidents
│       │       IR-001.docx
│       │       IR-002.docx
│       │       IR-003.docx
│       │       IR-004.docx
│       │       IR-005.docx
│       │
│       ├── inspections
│       │       INS-001.docx
│       │       INS-002.docx
│       │       INS-003.docx
│       │       INS-004.docx
│       │       INS-005.docx
│       │
│       ├── maintainance
│       │   └── ai4i_2020
│       │           ai4i2020.csv
│       │
│       ├── manuals
│       │   ├── compressor_manuals
│       │   ├── electrical
│       │   ├── instrumentation
│       │   ├── motor_manuals
│       │   ├── plc_manuals
│       │   ├── pump_manuals
│       │   └── valve_manuals
│       │
│       ├── p_and_id
│       │       462-Piping-and-Instrumentation-Diagrams.pdf
│       │       artofthepid-aiche-rbt11-15-19.pdf
│       │       PIDs.pdf
│       │
│       ├── sensors
│       │   └── cmapss
│       │
│       ├── sops
│       │
│       ├── spare_parts
│       │       Spare_Parts_Catalogue.docx
│       │
│       └── work_orders
│               WO-001.docx
│               ...
│               WO-010.docx
│
├── documentation
│       Dataset Selection and Justification.pdf
│       ontology.md
│
└── ontology
        industrial_ontology.json
```

---

# Development Roadmap

---

# Phase 0 — Project Setup ✅

### Status

Completed

### Deliverables

* Dataset collection
* Dataset justification
* Folder organization
* Ontology design

---

# Phase 1 — ETL Pipeline

## Goal

Convert every raw dataset into a standardized machine-readable format.

---

## Create

```
etl/

    __init__.py

    utils.py

    etl_equipment.py

    etl_spares.py

    etl_sops.py

    etl_manuals.py

    etl_workorders.py

    etl_incidents.py

    etl_inspections.py

    etl_ai4i.py

    etl_cmapss.py

    merge_data.py
```

---

## Expected Output

Everything should be written into

```
data/processed/
```

Example:

```
machines.csv

components.csv

sensor_readings.csv

faults.csv

failure_modes.csv

work_orders.csv

manuals.csv

sops.csv

spare_parts.csv

incidents.csv

inspections.csv

relationships.csv
```

---

# Phase 2 — Data Standardization

## Goal

Normalize all datasets into a common schema.

Examples

Different datasets may contain

```
Machine ID

Equipment ID

Asset Number
```

Convert all into

```
machine_id
```

Similarly,

```
OEM

Manufacturer

Vendor
```

becomes

```
manufacturer
```

Every dataset should use identical field names.

---

# Phase 3 — Data Cleaning

Tasks

* Remove duplicate entries
* Handle missing values
* Normalize naming conventions
* Standardize dates
* Standardize units
* Validate identifiers
* Remove corrupted rows

Output:

```
Clean, validated CSV files
```

---

# Phase 4 — Entity Extraction

Generate graph entities.

Entities include

* Machine
* Component
* Sensor
* Sensor Reading
* Fault
* Failure Mode
* Work Order
* Technician
* Maintenance Action
* Spare Part
* Manual
* SOP
* Manufacturer
* Location
* Inspection
* Incident

Each entity should have

* Unique ID
* Properties
* Source information

---

# Phase 5 — Relationship Generation

Generate graph relationships.

Examples

```
Machine
    HAS_COMPONENT
Component

Component
    MONITORED_BY
Sensor

Sensor
    GENERATES
SensorReading

SensorReading
    INDICATES
Fault

Fault
    LEADS_TO
FailureMode

FailureMode
    REQUIRES
MaintenanceAction

MaintenanceAction
    USES
SparePart

Machine
    HAS_MANUAL
Manual

Machine
    HAS_WORK_ORDER
WorkOrder
```

Output

```
relationships.csv
```

---

# Phase 6 — Neo4j Graph Construction

Create

```
neo4j/

    import_nodes.py

    import_relationships.py

    cypher_queries.py

    schema.cypher
```

Tasks

* Create node labels
* Create relationships
* Add indexes
* Add constraints
* Validate imports

Deliverable

Working Industrial Knowledge Graph

---

# Phase 7 — Graph Validation

Validate

* Node count
* Relationship count
* Duplicate nodes
* Broken relationships
* Missing references
* Invalid IDs

Run Cypher queries to verify integrity.

---

# Phase 8 — GraphRAG

Create

```
rag/

    ingest.py

    retriever.py

    graph_query.py

    llm.py

    prompt.py
```

Pipeline

```
User

↓

Question

↓

Entity Extraction

↓

Neo4j Query

↓

Relevant Context

↓

LLM

↓

Answer
```

---

# Phase 9 — Dashboard

Create

```
app/

    main.py

    pages/

    static/

    templates/

    api.py
```

Features

* Knowledge Graph visualization
* Machine search
* Failure history
* Maintenance history
* Chat interface
* Dashboard metrics

---

# Phase 10 — Testing

Test

* ETL scripts
* Graph import
* Cypher queries
* GraphRAG retrieval
* UI
* End-to-end pipeline

---

# Phase 11 — Documentation

Prepare

* Architecture Diagram
* Dataset Justification
* Ontology
* System Design
* Installation Guide
* User Guide
* API Documentation
* Demo Script

---

# Recommended Build Order

Follow this sequence without skipping steps.

```
Dataset Collection
        │
        ▼
Ontology
        │
        ▼
ETL
        │
        ▼
Data Cleaning
        │
        ▼
Entity Extraction
        │
        ▼
Relationship Generation
        │
        ▼
Neo4j Import
        │
        ▼
Validation
        │
        ▼
GraphRAG
        │
        ▼
Dashboard
        │
        ▼
Testing
        │
        ▼
Documentation
        │
        ▼
Final Demo
```

---

# Immediate Next Tasks

Priority order:

* [x] Collect datasets
* [x] Document dataset justification
* [x] Design ontology
* [ ] Create `etl/` directory
* [ ] Build `etl/utils.py`
* [ ] Parse `Equipment_Register.docx`
* [ ] Generate `machines.csv`
* [ ] Parse `Spare_Parts_Catalogue.docx`
* [ ] Generate `spare_parts.csv`
* [ ] Parse work orders
* [ ] Parse SOPs
* [ ] Parse manuals
* [ ] Parse AI4I dataset
* [ ] Parse NASA CMAPSS
* [ ] Merge all processed datasets
* [ ] Build Neo4j graph
* [ ] Validate graph
* [ ] Integrate GraphRAG
* [ ] Develop UI
* [ ] Final testing
* [ ] Prepare hackathon presentation

---

# Definition of Done

The project is considered complete when:

* All datasets are parsed automatically.
* Processed datasets are standardized.
* Neo4j contains the complete knowledge graph.
* Graph queries return correct results.
* GraphRAG answers maintenance questions accurately.
* The dashboard demonstrates graph exploration and AI-powered querying.
* Documentation enables another developer to reproduce the entire system from scratch.
