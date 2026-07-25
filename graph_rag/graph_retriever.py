from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any, Iterable, Mapping, Sequence
import time
from .config import GraphSchema, QueryConfig, load_settings
from .graph_connection import GraphConnection
from .query_validator import QueryValidator
start = time.perf_counter()

records = ...

elapsed = time.perf_counter()-start
def _serialize_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, dict):
        return {key: _serialize_value(item) for key, item in value.items()}

    if isinstance(value, (list, tuple, set)):
        return [_serialize_value(item) for item in value]

    if hasattr(value, "labels") and hasattr(value, "items"):
        payload = {key: _serialize_value(item) for key, item in dict(value.items()).items()}
        payload["labels"] = sorted(list(value.labels))
        payload["element_id"] = getattr(value, "element_id", None)
        return payload

    if hasattr(value, "type") and hasattr(value, "start_node") and hasattr(value, "end_node"):
        return {
            "type": getattr(value, "type", None),
            "element_id": getattr(value, "element_id", None),
            "start_node": _serialize_value(getattr(value, "start_node", None)),
            "end_node": _serialize_value(getattr(value, "end_node", None)),
            "properties": _serialize_value(dict(value.items()) if hasattr(value, "items") else {}),
        }

    return str(value)


def _serialize_record(record: Mapping[str, Any]) -> dict[str, Any]:
    return {key: _serialize_value(value) for key, value in record.items()}


class GraphRetriever:
    def __init__(
        self,
        connection: GraphConnection | None = None,
        validator: QueryValidator | None = None,
        query_config: QueryConfig | None = None,
    ):
        self.settings = load_settings()
        self.connection = connection or GraphConnection(self.settings.neo4j)
        self.validator = validator or QueryValidator(schema=self.settings.schema, connection=self.connection)
        self.query_config = query_config or self.settings.query

    def execute_cypher(self, cypher: str, parameters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        validation = self.validator.validate(cypher)
        if not validation.is_valid:
            raise ValueError("Cypher query failed validation: " + "; ".join(validation.errors))

        params = dict(parameters or {})

        def _work(tx: Any) -> list[dict[str, Any]]:
            result = tx.run(validation.normalized_query, params)
            return [_serialize_record(record.data()) for record in result]

        try:
            records = self.connection.execute_read(_work)

        except Exception as e:
            raise RuntimeError(
                f"""
        Neo4j query execution failed.

        Query:

        {validation.normalized_query}

        Parameters:

        {params}

        Error:

        {e}
        """
            )
        return {

            "query": validation.normalized_query,

            "parameters": params,

            "count": len(records),

            "records": records,

            "execution_time": elapsed,

            "validated": True,
        }

    def run_query(self, cypher: str, parameters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self.execute_cypher(cypher, parameters)

    def generic_query(self, cypher: str, parameters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self.execute_cypher(cypher, parameters)

    def get_machine(self, identifier: str, limit: int = 5) -> dict[str, Any]:
        cypher = (
            "MATCH (m:Machine) "
            "WHERE toLower(m.machine_id) = toLower($identifier) OR toLower(m.machine_name) CONTAINS toLower($identifier) "
            "RETURN m AS machine ORDER BY m.machine_name LIMIT $limit"
        )
        return self.execute_cypher(cypher, {"identifier": identifier, "limit": limit})

    def get_fault(self, identifier: str, limit: int = 5) -> dict[str, Any]:
        cypher = (
            "MATCH (f:Fault) "
            "WHERE toLower(f.fault_id) = toLower($identifier) OR toLower(f.fault_name) CONTAINS toLower($identifier) "
            "RETURN f AS fault ORDER BY f.fault_name LIMIT $limit"
        )
        return self.execute_cypher(cypher, {"identifier": identifier, "limit": limit})

    def get_component(self, identifier: str, limit: int = 5) -> dict[str, Any]:
        cypher = (
            "MATCH (c:Component) "
            "WHERE toLower(c.component_id) = toLower($identifier) OR toLower(c.component_name) CONTAINS toLower($identifier) "
            "RETURN c AS component ORDER BY c.component_name LIMIT $limit"
        )
        return self.execute_cypher(cypher, {"identifier": identifier, "limit": limit})

    def get_sensor(self, identifier: str, limit: int = 5) -> dict[str, Any]:
        cypher = (
            "MATCH (s:Sensor) "
            "WHERE toLower(s.sensor_id) = toLower($identifier) OR toLower(s.sensor_name) CONTAINS toLower($identifier) "
            "RETURN s AS sensor ORDER BY s.sensor_name LIMIT $limit"
        )
        return self.execute_cypher(cypher, {"identifier": identifier, "limit": limit})

    def search(self, query_text: str, limit: int | None = None) -> dict[str, Any]:
        terms = [term for term in re.findall(r"[A-Za-z0-9_\-]+", query_text.lower()) if len(term) > 1][:5]
        effective_limit = limit or self.query_config.search_limit

        if not terms:
            return {"query": query_text, "count": 0, "records": []}

        parameters = {"terms": terms, "limit": effective_limit}
        cypher = """
        CALL {
            MATCH (n:Machine)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.machine_name, '')) CONTAINS term OR toLower(coalesce(n.machine_id, '')) CONTAINS term)
            RETURN {label: 'Machine', id: n.machine_id, name: n.machine_name, type: n.machine_type, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Component)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.component_name, '')) CONTAINS term OR toLower(coalesce(n.component_id, '')) CONTAINS term)
            RETURN {label: 'Component', id: n.component_id, name: n.component_name, type: n.component_type, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Sensor)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.sensor_name, '')) CONTAINS term OR toLower(coalesce(n.sensor_id, '')) CONTAINS term)
            RETURN {label: 'Sensor', id: n.sensor_id, name: n.sensor_name, type: n.sensor_type, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Fault)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.fault_name, '')) CONTAINS term OR toLower(coalesce(n.fault_id, '')) CONTAINS term)
            RETURN {label: 'Fault', id: n.fault_id, name: n.fault_name, severity: n.severity, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:FailureMode)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.failure_name, '')) CONTAINS term OR toLower(coalesce(n.failure_id, '')) CONTAINS term)
            RETURN {label: 'FailureMode', id: n.failure_id, name: n.failure_name, category: n.failure_category, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:MaintenanceAction)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.maintenance_type, '')) CONTAINS term OR toLower(coalesce(n.maintenance_id, '')) CONTAINS term)
            RETURN {label: 'MaintenanceAction', id: n.maintenance_id, name: n.maintenance_type, level: n.maintenance_level, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:WorkOrder)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.work_order_id, '')) CONTAINS term OR toLower(coalesce(n.status, '')) CONTAINS term)
            RETURN {label: 'WorkOrder', id: n.work_order_id, status: n.status, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Incident)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.incident_id, '')) CONTAINS term OR toLower(coalesce(n.description, '')) CONTAINS term)
            RETURN {label: 'Incident', id: n.incident_id, severity: n.severity, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Inspection)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.inspection_id, '')) CONTAINS term OR toLower(coalesce(n.findings, '')) CONTAINS term)
            RETURN {label: 'Inspection', id: n.inspection_id, result: n.result, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Manual)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.manual_id, '')) CONTAINS term OR toLower(coalesce(n.title, '')) CONTAINS term)
            RETURN {label: 'Manual', id: n.manual_id, title: n.title, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:SOP)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.sop_id, '')) CONTAINS term OR toLower(coalesce(n.title, '')) CONTAINS term)
            RETURN {label: 'SOP', id: n.sop_id, title: n.title, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:SparePart)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.part_name, '')) CONTAINS term OR toLower(coalesce(n.part_id, '')) CONTAINS term)
            RETURN {label: 'SparePart', id: n.part_id, name: n.part_name, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:OperatingCondition)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.operating_condition_id, '')) CONTAINS term)
            RETURN {label: 'OperatingCondition', id: n.operating_condition_id, load: n.load, rpm: n.rpm, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Manufacturer)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.name, '')) CONTAINS term OR toLower(coalesce(n.manufacturer_id, '')) CONTAINS term)
            RETURN {label: 'Manufacturer', id: n.manufacturer_id, name: n.name, source_path: n.source_path} AS item
            UNION ALL
            MATCH (n:Document)
            WHERE any(term IN $terms WHERE toLower(coalesce(n.title, '')) CONTAINS term OR toLower(coalesce(n.document_id, '')) CONTAINS term)
            RETURN {label: 'Document', id: n.document_id, title: n.title, document_type: n.document_type, source_path: n.source_path} AS item
        }
        RETURN item
        LIMIT $limit
        """
        return self.execute_cypher(cypher, parameters)
