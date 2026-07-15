Industrial Predictive Maintenance Knowledge Graph Ontology (v1.0)
1. Purpose

The ontology provides a semantic representation of industrial assets, operational data, maintenance activities, documentation, and failure events. It enables intelligent querying, root cause analysis, predictive maintenance, and GraphRAG-based question answering.

2. Design Principles

We will follow these principles throughout the project:

Every entity must correspond to a real-world industrial object or concept.
Every relationship must represent a meaningful connection.
Every property must originate from one or more datasets.
Avoid duplicate information across entities.
Ensure extensibility for future data sources.
3. Entity Catalogue
Entity 1: Machine
Description

Represents a physical industrial machine or equipment monitored within the plant.

Why it exists

Everything in predictive maintenance revolves around machines. It is the central node.

Example
Machine:
ID = M001
Name = Air Compressor 1
Model = ACX-400
Status = Running
Properties
Property	Type	Source
machine_id	String	Equipment Register
machine_name	String	Equipment Register
machine_type	String	AI4I
manufacturer	String	Equipment Register
model	String	Equipment Register
installation_date	Date	Equipment Register
criticality	Integer	Synthetic Metadata
status	String	AI4I
Entity 2: Component
Description

A physical component belonging to a machine.

Examples

Bearing

Motor

Rotor

Gearbox

Valve

Cooling Fan
Why

Failures rarely happen to the entire machine.

They occur in components.

Properties
Property	Type
component_id	String
component_name	String
component_type	String
expected_life_hours	Integer
Entity 3: Sensor
Description

Represents sensors attached to components.

Examples

Temperature Sensor

Pressure Sensor

Vibration Sensor

RPM Sensor
Properties
Property	Type
sensor_id	String
sensor_name	String
sensor_type	String
unit	String
sampling_rate	Integer
Entity 4: SensorReading
Description

Stores time-series measurements.

This entity will become the largest part of the graph.

Sources

NASA CMAPSS

AI4I

Properties
Property	Type
reading_id	String
timestamp	DateTime
cycle	Integer
sensor_value	Float
operating_setting	Float
remaining_useful_life	Integer
Entity 5: Fault

Represents an abnormal condition detected from sensor readings.

Examples

High Temperature

Low Pressure

Abnormal Vibration

Overload

Properties

fault_id

fault_name

severity

description
Entity 6: FailureMode

Represents the actual failure.

Examples

Bearing Failure

Tool Wear

Heat Dissipation Failure

Power Failure

Rotor Crack

Properties

failure_id

failure_name

failure_category

severity

failure_probability
Entity 7: MaintenanceAction

Represents maintenance procedures.

Examples

Replace Bearing

Lubricate Shaft

Inspect Rotor

Calibrate Sensor

Properties

maintenance_id

maintenance_type

estimated_duration

maintenance_level

cost
Entity 8: WorkOrder

Represents maintenance history.

Properties

work_order_id

date

completion_date

priority

status

maintenance_cost
Entity 9: SparePart

Represents spare inventory.

Properties

part_id

part_name

quantity

supplier

unit_cost
Entity 10: SOP

Represents Standard Operating Procedures.

Properties

sop_id

title

version

department

revision_date
Entity 11: Manual

Represents equipment manuals.

Properties

manual_id

title

manufacturer

revision

language
Entity 12: Technician

Properties

technician_id

name

department

experience_level

certification
Entity 13: Manufacturer

Properties

manufacturer_id

name

country

website
Entity 14: Location

Represents plant hierarchy.

Examples

Plant

Building

Production Line

Section

Cell

Properties

location_id

plant

building

line

section
Entity 15: OperatingCondition

Represents the machine's operating environment.

Properties

load

rpm

ambient_temperature

humidity

production_rate
4. Relationship Catalogue

This is where the graph earns its keep.

Relationship	From	To	Why
HAS_COMPONENT	Machine	Component	Machine consists of components
MONITORED_BY	Component	Sensor	Component has sensors
GENERATES	Sensor	SensorReading	Sensor produces readings
OCCURS_UNDER	SensorReading	OperatingCondition	Reading taken under specific conditions
INDICATES	SensorReading	Fault	Reading suggests a fault
LEADS_TO	Fault	FailureMode	Fault can evolve into a failure
REQUIRES	FailureMode	MaintenanceAction	Failure dictates maintenance
USES	MaintenanceAction	SparePart	Maintenance consumes parts
DOCUMENTED_BY	MaintenanceAction	SOP	Procedure reference
HAS_MANUAL	Machine	Manual	Machine documentation
HAS_WORK_ORDER	Machine	WorkOrder	Maintenance history
PERFORMED_BY	WorkOrder	Technician	Assigned technician
MANUFACTURED_BY	Machine	Manufacturer	OEM information
INSTALLED_AT	Machine	Location	Physical placement
5. Cardinality
Relationship	Cardinality
Machine → Component	1:N
Component → Sensor	1:N
Sensor → SensorReading	1:N
SensorReading → Fault	N:1
Fault → FailureMode	N:1
FailureMode → MaintenanceAction	1:N
MaintenanceAction → SparePart	N:M
Machine → WorkOrder	1:N
WorkOrder → Technician	N:1
Machine → Manual	1:N
Machine → Manufacturer	N:1
Machine → Location	N:1
6. Dataset Coverage Matrix
Dataset	Entities Populated
NASA CMAPSS	Machine, SensorReading, OperatingCondition
AI4I Predictive Maintenance	Machine, Sensor, Fault, FailureMode, OperatingCondition
Equipment Register	Machine, Manufacturer, Location
Spare Parts Catalogue	SparePart
Equipment Manuals	Manual, Component
SOP Documents	SOP, MaintenanceAction
P&ID	Machine, Component, Location
Synthetic Work Orders	WorkOrder, Technician, MaintenanceAction