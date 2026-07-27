from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Sequence

from .config import GraphSchema, load_settings
from .llm_client import OpenAICompatibleClient
from .prompt_templates import (
    FEW_SHOT_CYPHER_EXAMPLES,
    build_correction_prompt,
    build_cypher_prompt,
    build_cypher_system_prompt,
)


def _strip_code_fences(text: str) -> str:
    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:cypher)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    # Extract only the Cypher query
    lines = cleaned.splitlines()

    for i, line in enumerate(lines):
        if line.strip().upper().startswith(("MATCH", "WITH", "CALL")):
            return "\n".join(lines[i:]).strip()

    return cleaned.strip()


class CypherGenerator:
    def __init__(self, client: OpenAICompatibleClient | None = None, schema: GraphSchema | None = None):
        self.settings = load_settings()
        self.schema = schema or self.settings.schema
        self.client = client or OpenAICompatibleClient(self.settings.llm)

    def generate(self, question: str) -> str:
        examples = self._select_examples(question)

        if self.client.enabled:
            prompt = build_cypher_prompt(
                question=question,
                schema=self.schema,
                examples=examples,
            )

            try:
                response = self.client.generate(
                    system_prompt=build_cypher_system_prompt(),
                    user_prompt=prompt,
                )

                cypher = _strip_code_fences(response)

                print("\n================ GENERATED CYPHER ================")
                print(f"Question : {question}")
                print(f"Examples : {len(examples)}")
                print(cypher)
                print("==================================================\n")

                return cypher

            except Exception as e:
                print("\n===== CYPHER GENERATION FAILED =====")
                print(type(e).__name__)
                print(e)
                print("Falling back to rule-based generation.\n")

        return self._rule_based_cypher(question)

    def repair(
        self,
        question: str,
        bad_query: str,
        errors: Sequence[str],
    ) -> str:

        if self.client.enabled:

            prompt = build_correction_prompt(
                question,
                bad_query,
                errors,
                self.schema,
            )

            try:

                response = self.client.generate(
                    system_prompt=build_cypher_system_prompt(),
                    user_prompt=prompt,
                )

                repaired = _strip_code_fences(response)

                print("\n================ REPAIRED CYPHER ================")
                print(repaired)
                print("=================================================\n")

                return repaired

            except Exception as e:

                print("\n===== CYPHER REPAIR FAILED =====")
                print(type(e).__name__)
                print(e)
                print("Using rule-based fallback.\n")

        return self._rule_based_cypher(question)
    def _select_examples(
        self,
        question: str,
        limit: int = 6,
    ) -> tuple:

        question = question.lower()

        scored = []

        for example in FEW_SHOT_CYPHER_EXAMPLES:

            score = 0

            for word in question.split():

                if word in example.question.lower():
                    score += 1

            scored.append((score, example))

        scored.sort(key=lambda x: x[0], reverse=True)

        return tuple(example for _, example in scored[:limit])
    def _rule_based_cypher(self, question: str) -> str:
        normalized = question.lower()

        if "high risk" in normalized or "high-risk" in normalized:
            return (
                "MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)-[:HAS_SENSOR]->(:Sensor)"
                "-[:GENERATES]->(:SensorReading)-[:DETECTED_FAULT]->(f:Fault) "
                "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, "
                "count(f) AS fault_count "
                "ORDER BY fault_count DESC LIMIT 5"
            )

        if "highest number of faults" in normalized or "most faults" in normalized:

            limit = 1

            match = re.search(r"\b(?:top|first)\s+(\d+)\b", normalized)

            if match:
                limit = int(match.group(1))

            return (
                "MATCH (m:Machine)-[:HAS_COMPONENT]->(:Component)-[:HAS_SENSOR]->(:Sensor)"
                "-[:GENERATES]->(:SensorReading)-[:DETECTED_FAULT]->(f:Fault) "
                "RETURN "
                "m.machine_id AS machine_id, "
                "m.machine_name AS machine_name, "
                "count(f) AS fault_count "
                f"ORDER BY fault_count DESC LIMIT {limit}"
            )

        if "manufacturer" in normalized and ("failure rate" in normalized or "highest failure" in normalized):
            return (
                "MATCH (m:Machine)-[:MANUFACTURED_BY]->(man:Manufacturer) "
                "OPTIONAL MATCH (m)-[:HAS_WORK_ORDER]->(wo:WorkOrder) "
                "OPTIONAL MATCH (m)-[:HAS_INSPECTION]->(i:Inspection) "
                "OPTIONAL MATCH (m)-[:HAS_INCIDENT]->(inc:Incident) "
                "RETURN man.manufacturer_id AS manufacturer_id, man.name AS name, "
                "count(DISTINCT wo) + count(DISTINCT i) + count(DISTINCT inc) AS failure_signals "
                "ORDER BY failure_signals DESC LIMIT 5"
            )

        if "tool wear" in normalized and "maintenance" in normalized:
            return (
                "MATCH (fm:FailureMode)-[:REQUIRES_ACTION]->(ma:MaintenanceAction) "
                "WHERE toLower(fm.failure_name) CONTAINS 'tool wear' "
                "RETURN fm.failure_name AS failure_name, ma.maintenance_id AS maintenance_id, "
                "ma.maintenance_type AS maintenance_type, ma.maintenance_level AS maintenance_level"
            )

        if "require inspection" in normalized or "requires inspection" in normalized:
            return (
                "MATCH (m:Machine)-[:HAS_INSPECTION]->(i:Inspection) "
                "RETURN DISTINCT m.machine_id AS machine_id, m.machine_name AS machine_name, i.inspection_id AS inspection_id "
                "ORDER BY m.machine_name LIMIT 25"
            )

        if "abnormal torque" in normalized:
            return (
                "MATCH (m:Machine)-[:HAS_SENSOR_READING]->(sr:SensorReading) "
                "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, sr.sensor_value AS sensor_value, sr.cycle AS cycle "
                "ORDER BY sr.sensor_value DESC LIMIT 25"
            )

        if "specific sop" in normalized or "connected to a sop" in normalized:
            return (
                "MATCH (m:Machine)-[:HAS_SOP]->(s:SOP) "
                "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, s.sop_id AS sop_id, s.title AS title "
                "ORDER BY m.machine_name LIMIT 25"
            )

        if "documents related" in normalized or "related document" in normalized:
            return (
                "MATCH (m:Machine)-[:HAS_DOCUMENT]->(d:Document) "
                "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, d.document_id AS document_id, d.title AS title "
                "ORDER BY d.title LIMIT 25"
            )

        if "components" in normalized and "maximum failures" in normalized:
            return (
                "MATCH (c:Component)<-[:HAS_COMPONENT]-(:Machine)-[:HAS_SENSOR_READING]->(:SensorReading)-[:DETECTED_FAULT]->(f:Fault) "
                "RETURN c.component_id AS component_id, c.component_name AS component_name, count(f) AS fault_count "
                "ORDER BY fault_count DESC LIMIT 10"
            )

        if "temperature" in normalized:
            return (
                "MATCH (m:Machine)-[:OPERATES_UNDER]->(oc:OperatingCondition) "
                "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, oc.ambient_temperature AS ambient_temperature, oc.load AS load, oc.rpm AS rpm "
                "ORDER BY oc.ambient_temperature DESC LIMIT 25"
            )

        return (
            "MATCH (m:Machine) OPTIONAL MATCH (m)-[:HAS_COMPONENT]->(c:Component) "
            "OPTIONAL MATCH (m)-[:HAS_SENSOR_READING]->(sr:SensorReading) "
            "OPTIONAL MATCH (m)-[:HAS_WORK_ORDER]->(wo:WorkOrder) "
            "RETURN m.machine_id AS machine_id, m.machine_name AS machine_name, count(DISTINCT c) AS component_count, "
            "count(DISTINCT sr) AS reading_count, count(DISTINCT wo) AS work_order_count "
            "ORDER BY reading_count DESC LIMIT 10"
        )
