from __future__ import annotations

from importlib import import_module
import time

from config.settings import (
    NEO4J_URI,
    NEO4J_USER,
    NEO4J_PASSWORD,
)
from graph_db.config import ENTITY_CONFIG

_neo4j = import_module("neo4j")
GraphDatabase = _neo4j.GraphDatabase

try:
    ServiceUnavailable = import_module("neo4j.exceptions").ServiceUnavailable
except Exception:  # pragma: no cover - fallback for minimal environments
    class ServiceUnavailable(Exception):
        pass


class Neo4jConnection:
    """
    Singleton-style Neo4j Connection Manager.

    Creates one driver that can be reused throughout
    the entire project.
    """

    _driver = None

    def __init__(self):
        if Neo4jConnection._driver is None:
            Neo4jConnection._driver = GraphDatabase.driver(
                NEO4J_URI,
                auth=(NEO4J_USER, NEO4J_PASSWORD),
                connection_timeout=120,
                max_connection_lifetime=3600,
                keep_alive=True,
                max_connection_pool_size=50,
            )

        self.driver = Neo4jConnection._driver

    def refresh(self):
        """
        Close and recreate the underlying driver.
        """
        self.close()
        self.__init__()

    def close(self):
        """
        Close the Neo4j driver.
        """
        if Neo4jConnection._driver:
            Neo4jConnection._driver.close()
            Neo4jConnection._driver = None

    def ensure_entity_indexes(self, entity_config: dict | None = None, timeout_seconds: int = 600):
        """
        Create unique constraints for all configured primary keys and wait until the
        backing indexes are ONLINE.
        """
        config = entity_config or ENTITY_CONFIG
        index_specs = []

        with self.driver.session() as session:
            for csv_name, item in config.items():
                label = item["label"]
                id_field = item["id"]
                constraint_name = f"{label.lower()}_{id_field}_uniq"
                statement = (
                    f"CREATE CONSTRAINT {constraint_name} IF NOT EXISTS "
                    f"FOR (n:{label}) REQUIRE n.{id_field} IS UNIQUE"
                )
                session.execute_write(lambda tx, cypher=statement: tx.run(cypher).consume())
                index_specs.append((label, id_field, csv_name))

        self._wait_for_indexes_online(index_specs, timeout_seconds=timeout_seconds)

    def _wait_for_indexes_online(self, index_specs: list[tuple[str, str, str]], timeout_seconds: int = 600):
        labels = [label for label, _, _ in index_specs]
        properties = [field for _, field, _ in index_specs]
        deadline = time.monotonic() + timeout_seconds

        while True:
            with self.driver.session() as session:
                result = session.run(
                    """
                    SHOW INDEXES YIELD labelsOrTypes, properties, state
                    WHERE any(label IN labelsOrTypes WHERE label IN $labels)
                      AND any(property IN properties WHERE property IN $properties)
                      AND state <> 'ONLINE'
                    RETURN count(*) AS remaining
                    """,
                    labels=labels,
                    properties=properties,
                )
                remaining = result.single()["remaining"]

            if remaining == 0:
                return

            if time.monotonic() >= deadline:
                raise TimeoutError(
                    f"Timed out waiting for Neo4j indexes to become ONLINE after {timeout_seconds} seconds"
                )

            time.sleep(2)

    def test_connection(self):
        """
        Verify database connectivity.
        """
        with self.driver.session() as session:
            try:
                result = session.run("RETURN 'Connected to Neo4j!' AS message")
                return result.single()["message"]
            except ServiceUnavailable:
                self.refresh()
                with self.driver.session() as retry_session:
                    result = retry_session.run("RETURN 'Connected to Neo4j!' AS message")
                    return result.single()["message"]