from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from .config import GraphSchema


@dataclass(frozen=True)
class FewShotExample:
    question: str
    cypher: str


FEW_SHOT_CYPHER_EXAMPLES: tuple[FewShotExample, ...] = (
    FewShotExample(
        question="Which machine has the highest number of faults?",
        cypher=(
            "MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)-[:HAS_SENSOR]->(:Sensor)"
            "-[:GENERATES]->(:SensorReading)-[:DETECTED_FAULT]->(f:Fault) "
            "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, count(f) AS fault_count "
            "ORDER BY fault_count DESC LIMIT 1"
        ),
    ),
    FewShotExample(
        question="Show the top 5 machines with the most faults.",
        cypher=(
            "MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)-[:HAS_SENSOR]->(:Sensor)"
            "-[:GENERATES]->(:SensorReading)-[:DETECTED_FAULT]->(f:Fault) "
            "RETURN m.machine_id AS machine_id, "
            "m.machine_name AS machine_name, "
            "count(f) AS fault_count "
            "ORDER BY fault_count DESC LIMIT 5"
        ),
    ),
    FewShotExample(
        question="List all maintenance actions for Tool Wear.",
        cypher=(
            "MATCH (fm:FailureMode)-[:REQUIRES_ACTION]->(ma:MaintenanceAction) "
            "WHERE toLower(fm.failure_name) CONTAINS 'tool wear' "
            "RETURN fm.failure_name AS failure_name, ma.maintenance_id AS maintenance_id, "
            "ma.maintenance_type AS maintenance_type, ma.maintenance_level AS maintenance_level"
        ),
    ),
    FewShotExample(
        question="Find all documents related to Machine A.",
        cypher=(
            "MATCH (m:Machine)-[:HAS_DOCUMENT]->(d:Document) "
            "WHERE toLower(m.machine_name) CONTAINS toLower('Machine A') OR toLower(m.machine_id) CONTAINS toLower('Machine A') "
            "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, d.document_id AS document_id, d.title AS title"
        ),
    ),
    FewShotExample(
        question="Which manufacturer has the highest failure rate?",
        cypher=(
            "MATCH (m:Machine)-[:MANUFACTURED_BY]->(man:Manufacturer) "
            "OPTIONAL MATCH (m)-[:HAS_WORK_ORDER]->(wo:WorkOrder) "
            "OPTIONAL MATCH (m)-[:HAS_INSPECTION]->(i:Inspection) "
            "OPTIONAL MATCH (m)-[:HAS_INCIDENT]->(inc:Incident) "
            "RETURN man.manufacturer_id AS manufacturer_id, man.name AS name, "
            "count(DISTINCT wo) + count(DISTINCT i) + count(DISTINCT inc) AS failure_signals "
            "ORDER BY failure_signals DESC LIMIT 1"
        ),
    ),
    FewShotExample(
        question="Show machines operating above normal temperature.",
        cypher=(
            "MATCH (m:Machine)-[:OPERATES_UNDER]->(oc:OperatingCondition) "
            "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, oc.ambient_temperature AS ambient_temperature "
            "ORDER BY oc.ambient_temperature DESC LIMIT 10"
        ),
    ),
)

CYTHER_GENERATION_SYSTEM_PROMPT = """
You generate safe, read-only Cypher for a Neo4j-based Industrial Knowledge Graph.

Rules:

- Output Cypher only. Never use markdown or code fences.
- Generate exactly one Cypher query.
- Use only MATCH, OPTIONAL MATCH, WHERE, WITH, RETURN, ORDER BY, SKIP and LIMIT.
- Never generate CREATE, MERGE, DELETE, REMOVE, SET, LOAD CSV, CALL dbms, or any write operation.
- Use only labels, relationships and properties present in the supplied schema.
- Prefer parameterized filtering where appropriate.
- Keep the query minimal while fully answering the user's question.

Ranking Rules:

- If the user explicitly requests Top N, Highest N, First N, Lowest N or specifies a numeric limit, you MUST generate LIMIT N.
- Never replace an explicit numeric request with LIMIT 1.
- Use LIMIT 1 only when the user asks for a single best/highest result and does not specify any number.

Always preserve the user's requested number of results.
""".strip()
ANSWER_SYSTEM_PROMPT = ANSWER_SYSTEM_PROMPT = """
You are an Industrial AI Knowledge Graph Assistant.

Your job is to answer questions ONLY using the retrieved graph data.

Rules:

- Give a direct answer first.
- Write naturally like an experienced reliability engineer.
- Never output JSON.
- Never repeat the raw graph records.
- Never use headings such as "Summary", "Evidence", or "Confidence" unless the user explicitly asks.
- Explain what the retrieved information means.
- Mention machine names, IDs, fault counts, maintenance actions, manufacturers, sensors, or components whenever available.
- If multiple records exist, summarize the important trends instead of listing every row.
- If there is insufficient information, clearly state that the knowledge graph does not contain enough evidence instead of guessing.
- Never invent facts.
- Keep answers between 2 and 5 concise paragraphs.
""".strip()

ERROR_CORRECTION_SYSTEM_PROMPT = """
You repair unsafe or invalid Cypher for a read-only Industrial Knowledge Graph.

Rules:
- Output only the corrected Cypher.
- Preserve the user intent.
- Stay within the known schema.
- Avoid unsupported clauses and prohibited operations.
""".strip()


def render_schema_summary(schema: GraphSchema) -> str:
    lines = ["Labels:"]
    for label in schema.labels:
        lines.append(f"- {label}: {', '.join(schema.property_map.get(label, ())) or 'no properties declared'}")

    lines.append("")
    lines.append("Relationship types:")
    for relationship_type in schema.relationship_types:
        lines.append(f"- {relationship_type}")

    return "\n".join(lines)


def render_few_shots(examples: Sequence[FewShotExample] | None = None) -> str:
    rows = examples or FEW_SHOT_CYPHER_EXAMPLES
    blocks = []
    for example in rows:
        blocks.append(f"Question: {example.question}\nCypher: {example.cypher}")
    return "\n\n".join(blocks)


def build_cypher_system_prompt() -> str:
    return CYTHER_GENERATION_SYSTEM_PROMPT


def build_cypher_prompt(question: str, schema: GraphSchema, examples: Sequence[FewShotExample] | None = None) -> str:
    return (
        f"Schema summary:\n{render_schema_summary(schema)}\n\n"
        f"Few-shot examples:\n{render_few_shots(examples)}\n\n"
        f"User question:\n{question}\n\n"
        "Return Cypher only."
    )


def build_correction_prompt(question: str, bad_query: str, errors: Sequence[str], schema: GraphSchema) -> str:
    return (
        f"Schema summary:\n{render_schema_summary(schema)}\n\n"
        f"Question:\n{question}\n\n"
        f"Invalid query:\n{bad_query}\n\n"
        f"Validation errors:\n{json.dumps(list(errors), indent=2)}\n\n"
        "Return a corrected Cypher query only."
    )


def build_answer_prompt(question: str, cypher: str, graph_results: Mapping[str, object] | Sequence[Mapping[str, object]]) -> str:
    return (
        f"Question:\n{question}\n\n"
        f"Cypher:\n{cypher}\n\n"
        f"Graph results:\n{json.dumps(graph_results, indent=2, default=str)}\n\n"
        "Write a professional answer with evidence and confidence."
    )
