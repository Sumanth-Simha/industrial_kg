from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Iterable

from .config import GraphSchema, load_settings
from .graph_connection import GraphConnection

FORBIDDEN_PATTERNS = (
    r"\bDELETE\b",
    r"\bDETACH\s+DELETE\b",
    r"\bCREATE\b",
    r"\bMERGE\b",
    r"\bSET\b",
    r"\bREMOVE\b",
    r"\bDROP\b",
    r"\bLOAD\s+CSV\b",
    r"\bFOREACH\b",
    r"\bCALL\s+dbms\b",
    r"\bCALL\s+apoc\b",
    r"\bAPOC\b",
)

ALLOWED_READ_KEYWORDS = (
    "MATCH",
    "OPTIONAL MATCH",
    "WITH",
    "RETURN",
    "ORDER BY",
    "LIMIT",
    "WHERE",
    "SKIP",
    "DISTINCT",
    "UNION",
    "ALL",
)

NODE_LABEL_PATTERN = re.compile(r"\([^)]+?:\s*([A-Za-z_][A-Za-z0-9_]*)")
REL_TYPE_PATTERN = re.compile(r"\[[^\]]*?:\s*([A-Za-z_][A-Za-z0-9_]*)")
PROPERTY_ACCESS_PATTERN = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\.([A-Za-z_][A-Za-z0-9_]*)")
NODE_PROPERTY_PATTERN = re.compile(r"\{([^{}]+)\}")
PROPERTY_KEY_PATTERN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*:")


@dataclass(frozen=True)
class CypherValidationResult:
    is_valid: bool
    errors: tuple[str, ...] = field(default_factory=tuple)
    normalized_query: str = ""


class QueryValidator:
    def __init__(self, schema: GraphSchema | None = None, connection: GraphConnection | None = None):
        self.settings = load_settings()
        self.schema = schema or self.settings.schema
        self.connection = connection
        self.allowed_labels = set(self.schema.labels)
        self.allowed_relationship_types = set(self.schema.relationship_types)
        self.allowed_properties = set(self.schema.property_keys)
        self._refresh_schema_from_database()

    def _refresh_schema_from_database(self) -> None:
        if self.connection is None:
            return

        try:
            # Check connectivity once before the metadata queries.  Without this,
            # an offline database causes three long retry loops during startup.
            self.connection.ping()
            labels = self.connection.execute_read(lambda tx: [record["label"] for record in tx.run("CALL db.labels() YIELD label RETURN label")])
            rels = self.connection.execute_read(lambda tx: [record["relationshipType"] for record in tx.run("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType")])
            props = self.connection.execute_read(lambda tx: [record["propertyKey"] for record in tx.run("CALL db.propertyKeys() YIELD propertyKey RETURN propertyKey")])
        except Exception:
            return

        self.allowed_labels.update(label for label in labels if label)
        self.allowed_relationship_types.update(rel for rel in rels if rel)
        self.allowed_properties.update(prop for prop in props if prop)

    def validate(self, cypher: str) -> CypherValidationResult:
        normalized = self._normalize(cypher)
        errors: list[str] = []

        if not normalized:
            upper = normalized.upper()

            if "MATCH" not in upper:
                errors.append("Cypher query must contain at least one MATCH clause.")

            if "RETURN" not in upper:
                errors.append("Cypher query must contain a RETURN clause.")
            return CypherValidationResult(False, ("Cypher query is empty.",), normalized)

        if ";" in normalized:
            errors.append("Multiple statements are not allowed.")

        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, normalized, flags=re.IGNORECASE):
                errors.append(f"Forbidden write or admin pattern detected: {pattern}")

        if not self._has_allowed_read_structure(normalized):
            errors.append("Query uses unsupported Cypher clauses.")
        if normalized.count("(") != normalized.count(")"):
            errors.append("Unbalanced parentheses detected.")

        if normalized.count("[") != normalized.count("]"):
            errors.append("Unbalanced relationship brackets detected.")
        labels = set(NODE_LABEL_PATTERN.findall(normalized))
        relationship_types = set(REL_TYPE_PATTERN.findall(normalized))
        property_keys = set(PROPERTY_ACCESS_PATTERN.findall(normalized))
        property_keys.update(self._keys_from_maps(normalized))

        unknown_labels = sorted(label for label in labels if label not in self.allowed_labels)
        unknown_relationships = sorted(rel for rel in relationship_types if rel not in self.allowed_relationship_types)
        unknown_properties = sorted(prop for prop in property_keys if prop not in self.allowed_properties)

        if unknown_labels:
            errors.append(f"Unknown labels: {', '.join(unknown_labels)}")
        if unknown_relationships:
            errors.append(f"Unknown relationship types: {', '.join(unknown_relationships)}")
        if unknown_properties:
            errors.append(f"Unknown properties: {', '.join(unknown_properties)}")
        # -----------------------------
        # Semantic validation
        # -----------------------------

        # Prevent SIZE() being used on a node variable
        size_node_pattern = re.compile(
            r"SIZE\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",
            re.IGNORECASE,
        )

        for match in size_node_pattern.finditer(normalized):
            variable = match.group(1)

            # Ignore property access like SIZE(m.name)
            if f"{variable}." not in normalized:
                errors.append(
                    f"Invalid use of SIZE() on node variable '{variable}'. "
                    "SIZE() may only be used on strings or lists."
                )

        # Prevent ordering by SIZE(node)
        if re.search(r"ORDER\s+BY\s+SIZE\s*\(", normalized, re.IGNORECASE):
            errors.append(
                "ORDER BY SIZE(node) is not valid Cypher."
            )

        return CypherValidationResult(not errors, tuple(errors), normalized)

    def _normalize(self, cypher: str) -> str:
        cypher = cypher.strip()

        cypher = re.sub(
            r"^```(?:cypher)?",
            "",
            cypher,
            flags=re.IGNORECASE,
        )

        cypher = re.sub(
            r"```$",
            "",
            cypher,
        )

        return re.sub(r"\s+", " ", cypher).strip()

    def _has_allowed_read_structure(self, cypher: str) -> bool:

        forbidden = [
            "CREATE",
            "MERGE",
            "DELETE",
            "SET",
            "REMOVE",
            "DROP",
            "LOAD CSV",
            "FOREACH",
            "CALL DBMS",
            "CALL APOC",
        ]

        upper = cypher.upper()

        return not any(token in upper for token in forbidden)

    def _keys_from_maps(self, cypher: str) -> set[str]:
        keys: set[str] = set()
        for map_body in NODE_PROPERTY_PATTERN.findall(cypher):
            keys.update(PROPERTY_KEY_PATTERN.findall(map_body))
        return keys
