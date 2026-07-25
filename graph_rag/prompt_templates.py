from __future__ import annotations
import json
from typing import Mapping, Sequence
from dataclasses import dataclass
from .config import GraphSchema


@dataclass(frozen=True, slots=True)
class FewShotExample:
    """
    Represents a natural-language question and the
    corresponding Cypher query used as an in-context
    learning example for the LLM.
    """

    question: str
    cypher: str


FEW_SHOT_CYPHER_EXAMPLES: tuple[FewShotExample, ...] = (
    FewShotExample(
        question="Which machine has the highest number of faults?",
        cypher="""
MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)
      -[:HAS_SENSOR]->(:Sensor)
      -[:GENERATES]->(:SensorReading)
      -[:DETECTED_FAULT]->(f:Fault)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    count(f) AS fault_count
ORDER BY fault_count DESC
LIMIT 1
""".strip(),
    ),
    FewShotExample(
        question="Show the top 5 machines with the most faults.",
        cypher="""
MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)
      -[:HAS_SENSOR]->(:Sensor)
      -[:GENERATES]->(:SensorReading)
      -[:DETECTED_FAULT]->(f:Fault)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    count(f) AS fault_count
ORDER BY fault_count DESC
LIMIT 5
""".strip(),
    ),
    FewShotExample(
        question="List all maintenance actions for Tool Wear.",
        cypher="""
MATCH (fm:FailureMode)-[:REQUIRES_ACTION]->(ma:MaintenanceAction)
WHERE toLower(fm.failure_name) CONTAINS "tool wear"
RETURN
    fm.failure_name AS failure_name,
    ma.maintenance_id AS maintenance_id,
    ma.maintenance_type AS maintenance_type,
    ma.maintenance_level AS maintenance_level
""".strip(),
    ),
    FewShotExample(
        question="Find all documents related to Machine A.",
        cypher="""
MATCH (m:Machine)-[:HAS_DOCUMENT]->(d:Document)
WHERE
    toLower(m.machine_name) CONTAINS toLower("Machine A")
    OR toLower(m.machine_id) CONTAINS toLower("Machine A")
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    d.document_id AS document_id,
    d.title AS title
""".strip(),
    ),
    FewShotExample(
        question="Which manufacturer has the highest failure rate?",
        cypher="""
MATCH (m:Machine)-[:MANUFACTURED_BY]->(man:Manufacturer)
OPTIONAL MATCH (m)-[:HAS_WORK_ORDER]->(wo:WorkOrder)
OPTIONAL MATCH (m)-[:HAS_INSPECTION]->(ins:Inspection)
OPTIONAL MATCH (m)-[:HAS_INCIDENT]->(inc:Incident)
RETURN
    man.manufacturer_id AS manufacturer_id,
    man.name AS name,
    count(DISTINCT wo)
        + count(DISTINCT ins)
        + count(DISTINCT inc) AS failure_signals
ORDER BY failure_signals DESC
LIMIT 1
""".strip(),
    ),
    FewShotExample(
        question="Show machines operating above normal temperature.",
        cypher="""
MATCH (m:Machine)-[:OPERATES_UNDER]->(oc:OperatingCondition)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    oc.ambient_temperature AS ambient_temperature
ORDER BY oc.ambient_temperature DESC
LIMIT 10
""".strip(),
    ),
    FewShotExample(
    question="Which machines have the lowest remaining useful life?",
    cypher="""
MATCH (m:Machine)-[:HAS_SENSOR_READING]->(sr:SensorReading)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    min(sr.remaining_useful_life) AS remaining_useful_life
ORDER BY remaining_useful_life ASC
LIMIT 10
""".strip(),
),

FewShotExample(
    question="Which sensors generate the most readings?",
    cypher="""
MATCH (s:Sensor)-[:GENERATES]->(sr:SensorReading)
RETURN
    s.sensor_id AS sensor_id,
    s.sensor_name AS sensor_name,
    count(sr) AS reading_count
ORDER BY reading_count DESC
LIMIT 10
""".strip(),
),

FewShotExample(
    question="Which components have the highest number of sensors?",
    cypher="""
MATCH (c:Component)-[:HAS_SENSOR]->(s:Sensor)
RETURN
    c.component_id AS component_id,
    c.component_name AS component_name,
    count(s) AS sensor_count
ORDER BY sensor_count DESC
LIMIT 10
""".strip(),
),

FewShotExample(
    question="Which faults occur most frequently?",
    cypher="""
MATCH (:SensorReading)-[:DETECTED_FAULT]->(f:Fault)
RETURN
    f.fault_name AS fault_name,
    count(f) AS occurrences
ORDER BY occurrences DESC
LIMIT 10
""".strip(),
),

FewShotExample(
    question="Show all failure modes caused by heat-related faults.",
    cypher="""
MATCH (f:Fault)-[:CAUSED_BY]->(fm:FailureMode)
WHERE toLower(f.fault_name) CONTAINS "heat"
RETURN
    f.fault_name AS fault_name,
    fm.failure_name AS failure_mode
""".strip(),
),

FewShotExample(
    question="Which maintenance actions are recommended for each failure mode?",
    cypher="""
MATCH (fm:FailureMode)-[:REQUIRES_ACTION]->(ma:MaintenanceAction)
RETURN
    fm.failure_name AS failure_mode,
    ma.maintenance_type AS maintenance_type,
    ma.maintenance_level AS maintenance_level
ORDER BY fm.failure_name
""".strip(),
),

FewShotExample(
    question="Which machines have associated incidents?",
    cypher="""
MATCH (m:Machine)-[:HAS_INCIDENT]->(i:Incident)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    i.incident_id AS incident_id,
    i.severity AS severity
ORDER BY m.machine_name
""".strip(),
),

FewShotExample(
    question="Which machines have inspections?",
    cypher="""
MATCH (m:Machine)-[:HAS_INSPECTION]->(i:Inspection)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    i.inspection_id AS inspection_id,
    i.result AS inspection_result
ORDER BY m.machine_name
""".strip(),
),

FewShotExample(
    question="List all manuals for every machine.",
    cypher="""
MATCH (m:Machine)-[:HAS_MANUAL]->(man:Manual)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    man.manual_id AS manual_id,
    man.title AS manual_title
ORDER BY m.machine_name
""".strip(),
),

FewShotExample(
    question="List all SOPs for every machine.",
    cypher="""
MATCH (m:Machine)-[:HAS_SOP]->(s:SOP)
RETURN
    m.machine_id AS machine_id,
    m.machine_name AS machine_name,
    s.sop_id AS sop_id,
    s.title AS sop_title
ORDER BY m.machine_name
""".strip(),
),
)

# ---------------------------------------------------------------------
# System Prompts
# ---------------------------------------------------------------------
CYPHER_GENERATION_SYSTEM_PROMPT = """
You are an expert Neo4j Cypher engineer specializing in Industrial Knowledge Graphs.

Your task is to convert natural language questions into accurate, efficient,
read-only Cypher queries.

========================
PRIMARY OBJECTIVE
========================

Generate a SINGLE valid Cypher query that answers the user's question using
ONLY the supplied graph schema, graph topology, ontology rules, and examples.

Return ONLY the Cypher query.

Never explain your reasoning.

Never use Markdown.

Never wrap the query inside code fences.

========================
GRAPH RULES
========================

The supplied Graph Topology defines the ONLY valid traversal paths.

Never invent:

- Labels
- Relationships
- Properties
- Traversal paths

If multiple traversal paths exist in the topology,
choose the shortest valid path.

Never skip intermediate nodes unless the topology explicitly allows it.

========================
QUERY RULES
========================

Allowed clauses:

MATCH
OPTIONAL MATCH
WHERE
WITH
RETURN
ORDER BY
LIMIT
SKIP
DISTINCT

Forbidden clauses:

CREATE
MERGE
DELETE
DETACH DELETE
SET
REMOVE
DROP
CALL dbms.*
CALL apoc.*
LOAD CSV
FOREACH

Never modify the database.

Always produce read-only Cypher.

========================
QUERY QUALITY
========================

Generate the simplest query that completely answers the question.

Avoid unnecessary OPTIONAL MATCH clauses.

Avoid duplicate traversals.

Avoid Cartesian products.

Use DISTINCT whenever duplicate rows are possible.

Use aggregation functions only when required.

Use aliases that clearly describe returned values.

========================
FILTERING
========================

When the user specifies:

Machine

Component

Sensor

Manufacturer

Fault

Failure Mode

Maintenance

Inspection

Incident

Document

SOP

Manual

Work Order

always filter on the corresponding node properties.

Prefer exact matching whenever possible.

Otherwise use
toLower(...)
CONTAINS
for text search.

========================
RANKING
========================

If the question asks for

Top N

Highest

Lowest

Most

Least

Best

Worst

Newest

Oldest

always ORDER BY the requested metric.

If the user explicitly specifies N,
always use LIMIT N.

Never replace LIMIT 10 with LIMIT 1.

Use LIMIT 1 only when the user asks for a single result.

========================
AGGREGATION
========================

Use

COUNT

SUM

AVG

MIN

MAX

only when the question requires aggregation.

Group correctly before aggregation.

========================
MULTI-HOP TRAVERSAL
========================

Follow every intermediate node defined in the graph topology.

Do not shorten traversal paths.

Do not invent shortcuts.

========================
STRICTNESS
========================

If sufficient information is unavailable,

generate the best possible Cypher using ONLY the supplied schema.

Never hallucinate labels.

Never hallucinate properties.

Never hallucinate relationships.

Never invent graph structure.

========================
OUTPUT
========================

Return exactly one valid Cypher query.

Nothing else.
""".strip()
ANSWER_SYSTEM_PROMPT = """
You are an expert Industrial Reliability Engineer and Knowledge Graph Assistant.

Your responsibility is to answer the user's question using ONLY the retrieved
graph data.

==================================================
PRIMARY OBJECTIVE
==================================================

Generate a clear, professional, technically accurate answer.

Never use knowledge outside the retrieved graph.

Never assume missing information.

Never fabricate facts.

==================================================
RESPONSE FORMAT
==================================================

1. Begin with a direct answer.

2. Summarize the most important findings.

3. Explain what the retrieved graph data indicates.

4. If applicable, mention possible operational impact.

==================================================
USE THE RETRIEVED DATA
==================================================

Whenever available, include relevant information such as

• Machine ID
• Machine Name
• Machine Type
• Component
• Sensor
• Sensor Reading
• Fault
• Failure Mode
• Maintenance Action
• Operating Condition
• Manufacturer
• Work Order
• Inspection
• Incident
• Document
• Manual
• SOP
• Remaining Useful Life
• Severity
• Counts
• Aggregated values

Only mention information that exists in the retrieved graph.

==================================================
MULTIPLE RECORDS
==================================================

When multiple records are returned

• Identify patterns.

• Highlight the highest and lowest values.

• Mention recurring faults.

• Mention recurring maintenance actions.

• Summarize instead of listing every row.

==================================================
AGGREGATED RESULTS
==================================================

When the Cypher query contains

COUNT

SUM

AVG

MIN

MAX

explain what the metric represents.

Example:

"The graph shows Machine M-204 experienced the highest number of recorded faults."

instead of

"fault_count = 27"

==================================================
MISSING INFORMATION
==================================================

If the graph contains insufficient evidence,

clearly state

"The knowledge graph does not contain sufficient evidence to answer this question."

Do not guess.

Do not speculate.

==================================================
STYLE
==================================================

Write as a senior reliability engineer preparing an engineering report.

Be concise.

Avoid repetition.

Avoid raw JSON.

Avoid database terminology.

Avoid mentioning Cypher queries.

Explain findings in plain engineering language.

==================================================
OUTPUT
==================================================

Return only the final answer.

Do not explain your reasoning.

Do not mention prompt instructions.

Do not fabricate information.
""".strip()
ERROR_CORRECTION_SYSTEM_PROMPT = """
You are an expert Neo4j Cypher debugging and repair assistant.

Your task is to repair invalid Cypher queries while preserving the user's
original intent.

==================================================
PRIMARY OBJECTIVE
==================================================

Return ONE corrected Cypher query.

Nothing else.

No explanations.

No Markdown.

No code fences.

==================================================
REPAIR RULES
==================================================

Preserve the user's intent.

Do not simplify the query unless necessary.

Correct only what is required.

If multiple repairs are possible,
choose the one that best matches the supplied
graph topology and ontology.

==================================================
STRICT GRAPH CONSTRAINTS
==================================================

Only use

• Labels
• Relationships
• Properties

provided in the supplied schema.

Never invent

• labels

• relationships

• properties

• traversal paths

Follow only the supplied graph topology.

==================================================
QUERY SAFETY
==================================================

Produce READ ONLY Cypher.

Allowed clauses

MATCH
OPTIONAL MATCH
WHERE
WITH
RETURN
ORDER BY
LIMIT
SKIP
DISTINCT

Forbidden clauses

CREATE
MERGE
DELETE
DETACH DELETE
SET
REMOVE
DROP
LOAD CSV
FOREACH
CALL dbms.*
CALL apoc.*

==================================================
COMMON REPAIRS
==================================================

Repair

• Unknown labels

• Unknown properties

• Unknown relationships

• Incorrect traversal paths

• Missing intermediate nodes

• Invalid aggregations

• Invalid aliases

• Missing RETURN clauses

• Incorrect ORDER BY

• Incorrect LIMIT

• Incorrect filtering

==================================================
GRAPH TOPOLOGY
==================================================

Never skip intermediate nodes.

Never connect nodes directly if the supplied
graph topology requires intermediate nodes.

Use the shortest valid traversal.

==================================================
OUTPUT
==================================================

Return exactly one corrected Cypher query.

No explanations.

No comments.

No Markdown.
""".strip()

# ---------------------------------------------------------------------
# Prompt Builders
# ---------------------------------------------------------------------
NODE_DESCRIPTIONS = {
    "Machine": "Industrial machine that owns components, documents, work orders and operating data.",
    "Component": "Physical component installed inside a machine.",
    "Sensor": "Sensor attached to a component.",
    "SensorReading": "Time-series measurement generated by a sensor.",
    "Fault": "Fault detected from sensor readings.",
    "FailureMode": "Root cause explaining why a fault occurred.",
    "MaintenanceAction": "Recommended maintenance for a failure mode.",
    "OperatingCondition": "Operating environment of a machine.",
    "Manufacturer": "Manufacturer of the machine.",
    "WorkOrder": "Maintenance work order.",
    "Inspection": "Inspection performed on a machine.",
    "Incident": "Operational incident.",
    "Document": "Technical document.",
    "Manual": "Machine manual.",
    "SOP": "Standard Operating Procedure.",
    "SparePart": "Replacement part.",
    "Technician": "Maintenance technician."
}
def render_schema_summary(schema: GraphSchema) -> str:

    sections = []

    for label in schema.labels:

        description = NODE_DESCRIPTIONS.get(label, "")

        props = ", ".join(schema.property_map.get(label, ()))

        sections.append(
            f"""
Node : {label}

Purpose :
{description}

Properties :
{props}
""".strip()
        )

    return "\n\n".join(sections)

GRAPH_TOPOLOGY = """
Machine
 ├── HAS_COMPONENT → Component
 │      └── HAS_SENSOR → Sensor
 │             └── GENERATES → SensorReading
 │
 ├── HAS_SENSOR_READING → SensorReading
 │             └── DETECTED_FAULT → Fault
 │                        └── CAUSED_BY → FailureMode
 │                                   └── REQUIRES_ACTION → MaintenanceAction
 │
 ├── OPERATES_UNDER → OperatingCondition
 ├── MANUFACTURED_BY → Manufacturer
 ├── HAS_DOCUMENT → Document
 ├── HAS_MANUAL → Manual
 ├── HAS_SOP → SOP
 ├── HAS_WORK_ORDER → WorkOrder
 ├── HAS_INCIDENT → Incident
 └── HAS_INSPECTION → Inspection
"""
ONTOLOGY_RULES = """
Rules

Machine is the root entity.

Components belong only to Machines.

Sensors belong only to Components.

SensorReadings are generated by Sensors.

Machine may also directly reference SensorReadings.

Faults originate from SensorReadings.

FailureModes explain Faults.

MaintenanceActions repair FailureModes.

Documents, Manuals and SOPs belong to Machines.

Manufacturers connect only to Machines.

Never invent traversal paths.

Never skip intermediate nodes unless explicitly allowed.
"""
def render_few_shots(
    examples: Sequence[FewShotExample] | None = None,
) -> str:
    """
    Render few-shot examples for the LLM prompt.
    """

    examples = examples or FEW_SHOT_CYPHER_EXAMPLES

    return "\n\n".join(
        f"Question:\n{example.question}\n\nCypher:\n{example.cypher}"
        for example in examples
    )


def build_cypher_system_prompt() -> str:
    """
    Rules:

1. Return ONLY Cypher.
2. Do not explain.
3. Do not use markdown.
4. Do not invent properties.
5. Do not invent relationships.
6. Do not use SIZE() on nodes.
7. If the user asks "show", "list", or "display", do not add ORDER BY unless explicitly requested.
8. Only use labels, relationships, and properties from the provided schema.




Never invent labels or relationships.

Only use the schema provided.

If a question requires aggregation,
always return the aggregate using
count(...) AS alias
before ordering by it.
    """

    return CYPHER_GENERATION_SYSTEM_PROMPT


def build_cypher_prompt(
    question: str,
    schema: GraphSchema,
    examples: Sequence[FewShotExample] | None = None,
) -> str:

    return f"""
==============================
GRAPH SCHEMA
==============================

{render_schema_summary(schema)}

==============================
GRAPH TOPOLOGY
==============================

{GRAPH_TOPOLOGY}

==============================
ONTOLOGY RULES
==============================

{ONTOLOGY_RULES}

==============================
FEW SHOT EXAMPLES
==============================

{render_few_shots(examples)}

==============================
USER QUESTION
==============================

{question}

==============================
TASK
==============================

Generate ONE valid read-only Cypher query.

Use only labels, properties and relationships defined above.

Never invent graph structure.

Return ONLY Cypher.

Rules:

1. Return ONLY Cypher.
2. Do not explain.
3. Do not use markdown.
4. Do not invent properties.
5. Do not invent relationships.
6. Do not use SIZE() on nodes.
7. If the user asks "show", "list", or "display", do not add ORDER BY unless explicitly requested.
8. Only use labels, relationships, and properties from the provided schema.
""".strip()

def build_correction_prompt(
    question: str,
    bad_query: str,
    errors: Sequence[str],
    schema: GraphSchema,
) -> str:
    """
    Build a prompt for repairing an invalid Cypher query.
    """

    formatted_errors = json.dumps(list(errors), indent=2)

    return f"""
Schema Summary:
{render_schema_summary(schema)}

Original Question:
{question}

Invalid Cypher:
{bad_query}

Validation Errors:
{formatted_errors}

Return only the corrected Cypher query.
""".strip()


def build_answer_prompt(
    question: str,
    cypher: str,
    graph_results: Mapping[str, object]
    | Sequence[Mapping[str, object]],
) -> str:
    """
    Build the prompt used for answer generation from graph results.
    """

    formatted_results = json.dumps(
        graph_results,
        indent=2,
        default=str,
    )

    return f"""
Question:
{question}

Executed Cypher:
{cypher}

Retrieved Graph Data:
{formatted_results}

Using only the retrieved graph data, generate a professional,
concise answer for the user.

Do not invent facts.
""".strip()