from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()
from dataclasses import dataclass
from typing import Final


def _env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    return value.strip() if value and value.strip() else default


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    try:
        return float(value)
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Neo4jConfig:
    uri: str
    user: str
    password: str
    database: str | None = None
    connection_timeout: int = 120
    max_connection_lifetime: int = 3600
    keep_alive: bool = True
    max_connection_pool_size: int = 50
    fetch_size: int = 1000


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    base_url: str
    api_key: str
    model: str
    temperature: float = 0.1
    max_tokens: int = 900
    timeout_seconds: int = 120
    retry_count: int = 3
    enabled: bool = True


@dataclass(frozen=True)
class QueryConfig:
    max_results: int = 25
    search_limit: int = 10
    retry_count: int = 2
    timeout_seconds: int = 30
    allow_where: bool = True


@dataclass(frozen=True)
class GraphSchema:
    labels: tuple[str, ...]
    relationship_types: tuple[str, ...]
    property_map: dict[str, tuple[str, ...]]

    @property
    def property_keys(self) -> tuple[str, ...]:
        keys = sorted({key for values in self.property_map.values() for key in values})
        return tuple(keys)

    def label_summary(self) -> str:
        return ", ".join(self.labels)

    def relationship_summary(self) -> str:
        return ", ".join(self.relationship_types)


@dataclass(frozen=True)
class GraphRAGSettings:
    neo4j: Neo4jConfig
    llm: LLMConfig
    query: QueryConfig
    schema: GraphSchema


GRAPH_LABELS: Final[tuple[str, ...]] = (
    "Machine",
    "Component",
    "Sensor",
    "SensorReading",
    "Fault",
    "FailureMode",
    "MaintenanceAction",
    "OperatingCondition",
    "Manufacturer",
    "WorkOrder",
    "Inspection",
    "Incident",
    "Document",
    "SOP",
    "Manual",
    "SparePart",
    "Technician",
)

GRAPH_RELATIONSHIP_TYPES: Final[tuple[str, ...]] = (
    "HAS_COMPONENT",
    "HAS_SENSOR",
    "HAS_SENSOR_READING",
    "OPERATES_UNDER",
    "GENERATES",
    "DETECTED_FAULT",
    "CAUSED_BY",
    "REQUIRES_ACTION",
    "MANUFACTURED_BY",
    "HAS_DOCUMENT",
    "HAS_MANUAL",
    "HAS_SOP",
    "HAS_WORK_ORDER",
    "HAS_INCIDENT",
    "HAS_INSPECTION",
)

GRAPH_PROPERTY_MAP: Final[dict[str, tuple[str, ...]]] = {
    "Machine": (
        "machine_id",
        "machine_name",
        "machine_type",
        "manufacturer",
        "model",
        "installation_date",
        "criticality",
        "status",
        "source_path",
    ),
    "Component": (
        "component_id",
        "machine_id",
        "component_name",
        "component_type",
        "expected_life_hours",
        "source_path",
    ),
    "Sensor": (
        "sensor_id",
        "component_id",
        "sensor_name",
        "sensor_type",
        "unit",
        "sampling_rate",
        "source_path",
    ),
    "SensorReading": (
        "reading_id",
        "sensor_id",
        "machine_id",
        "timestamp",
        "cycle",
        "sensor_value",
        "operating_setting",
        "remaining_useful_life",
        "source_path",
    ),
    "Fault": (
        "fault_id",
        "reading_id",
        "fault_name",
        "severity",
        "description",
        "source_path",
    ),
    "FailureMode": (
        "failure_id",
        "fault_id",
        "failure_name",
        "failure_category",
        "severity",
        "failure_probability",
        "source_path",
    ),
    "MaintenanceAction": (
        "maintenance_id",
        "failure_id",
        "maintenance_type",
        "estimated_duration",
        "maintenance_level",
        "cost",
        "source_path",
    ),
    "OperatingCondition": (
        "operating_condition_id",
        "machine_id",
        "load",
        "rpm",
        "ambient_temperature",
        "humidity",
        "production_rate",
        "source_path",
    ),
    "Manufacturer": (
        "manufacturer_id",
        "name",
        "country",
        "website",
        "source_path",
    ),
    "WorkOrder": (
        "work_order_id",
        "machine_id",
        "date",
        "completion_date",
        "priority",
        "status",
        "maintenance_cost",
        "source_path",
    ),
    "Inspection": (
        "inspection_id",
        "machine_id",
        "date",
        "result",
        "findings",
        "source_path",
    ),
    "Incident": (
        "incident_id",
        "machine_id",
        "date",
        "severity",
        "description",
        "source_path",
    ),
    "Document": (
        "document_id",
        "document_type",
        "title",
        "machine_id",
        "source_path",
        "content_preview",
    ),
    "SOP": (
        "sop_id",
        "machine_id",
        "title",
        "version",
        "department",
        "revision_date",
        "source_path",
    ),
    "Manual": (
        "manual_id",
        "machine_id",
        "title",
        "manufacturer",
        "revision",
        "language",
        "source_path",
    ),
    "SparePart": (
        "part_id",
        "part_name",
        "quantity",
        "supplier",
        "unit_cost",
        "source_path",
    ),
    "Technician": (
        "technician_id",
        "name",
        "department",
        "experience_level",
        "certification",
        "source_path",
    ),
}


def load_neo4j_config() -> Neo4jConfig:
    return Neo4jConfig(
        uri=_env_str("NEO4J_URI", "bolt://localhost:7687"),
        user=_env_str("NEO4J_USER", "neo4j"),
        password=_env_str("NEO4J_PASSWORD", "password"),
        database=os.getenv("NEO4J_DATABASE") or None,
        # Fail quickly when Neo4j is unavailable.  A web request should return an
        # actionable error instead of outliving the frontend request timeout.
        connection_timeout=_env_int("NEO4J_CONNECTION_TIMEOUT", 3),
        max_connection_lifetime=_env_int("NEO4J_MAX_CONNECTION_LIFETIME", 3600),
        keep_alive=_env_bool("NEO4J_KEEP_ALIVE", True),
        max_connection_pool_size=_env_int("NEO4J_MAX_CONNECTION_POOL_SIZE", 50),
        fetch_size=_env_int("NEO4J_FETCH_SIZE", 1000),
    )


def load_llm_config() -> LLMConfig:
    provider = _env_str("GRAPH_RAG_LLM_PROVIDER", "openai-compatible")
    enabled = _env_bool("GRAPH_RAG_LLM_ENABLED", True)
    if provider.lower() in {"disabled", "mock", "none"}:
        enabled = False

    return LLMConfig(
        provider=provider,
        base_url=_env_str("GRAPH_RAG_LLM_BASE_URL", "https://api.openai.com/v1"),
        api_key=_env_str("GRAPH_RAG_LLM_API_KEY", ""),
        model=_env_str("GRAPH_RAG_LLM_MODEL", "gpt-4.1-mini"),
        temperature=_env_float("GRAPH_RAG_LLM_TEMPERATURE", 0.1),
        max_tokens=_env_int("GRAPH_RAG_LLM_MAX_TOKENS", 900),
        # Each question can need two model calls (Cypher plus answer), so keep
        # each call bounded well below the browser request limit.
        timeout_seconds=_env_int("GRAPH_RAG_LLM_TIMEOUT_SECONDS", 30),
        retry_count=_env_int("GRAPH_RAG_LLM_RETRY_COUNT", 2),
        enabled=enabled,
    )


def load_query_config() -> QueryConfig:
    return QueryConfig(
        max_results=_env_int("GRAPH_RAG_MAX_RESULTS", 25),
        search_limit=_env_int("GRAPH_RAG_SEARCH_LIMIT", 10),
        retry_count=_env_int("GRAPH_RAG_QUERY_RETRY_COUNT", 2),
        timeout_seconds=_env_int("GRAPH_RAG_QUERY_TIMEOUT_SECONDS", 30),
        allow_where=_env_bool("GRAPH_RAG_ALLOW_WHERE", True),
    )


def build_schema() -> GraphSchema:
    return GraphSchema(
        labels=GRAPH_LABELS,
        relationship_types=GRAPH_RELATIONSHIP_TYPES,
        property_map=GRAPH_PROPERTY_MAP,
    )


def load_settings() -> GraphRAGSettings:
    return GraphRAGSettings(
        neo4j=load_neo4j_config(),
        llm=load_llm_config(),
        query=load_query_config(),
        schema=build_schema(),
    )
