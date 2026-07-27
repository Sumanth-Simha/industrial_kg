from __future__ import annotations

import threading
import time
from importlib import import_module
from typing import Any, Callable
from urllib.parse import urlparse
import socket

from .config import Neo4jConfig, load_neo4j_config

_neo4j = import_module("neo4j")
GraphDatabase = _neo4j.GraphDatabase

_neo4j_exceptions = import_module("neo4j.exceptions")
ServiceUnavailable = getattr(_neo4j_exceptions, "ServiceUnavailable", Exception)
TransientError = getattr(_neo4j_exceptions, "TransientError", Exception)
SessionExpired = getattr(_neo4j_exceptions, "SessionExpired", Exception)
Neo4jError = getattr(_neo4j_exceptions, "Neo4jError", Exception)


class GraphConnection:
    _driver = None
    _lock = threading.Lock()

    def __init__(self, config: Neo4jConfig | None = None):
        self.config = config or load_neo4j_config()

        self._ensure_driver()

    def _ensure_driver(self) -> None:
        if GraphConnection._driver is not None:
            self.driver = GraphConnection._driver
            return

        with GraphConnection._lock:
            if GraphConnection._driver is None:
                GraphConnection._driver = GraphDatabase.driver(
                    self.config.uri,
                    auth=(self.config.user, self.config.password),
                    connection_timeout=self.config.connection_timeout,
                    max_connection_lifetime=self.config.max_connection_lifetime,
                    keep_alive=self.config.keep_alive,
                    max_connection_pool_size=self.config.max_connection_pool_size,
                )

        self.driver = GraphConnection._driver

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def close(self):
        with GraphConnection._lock:
            if GraphConnection._driver is not None:
                GraphConnection._driver.close()
                GraphConnection._driver = None

    def refresh(self):
        self.close()
        self._ensure_driver()

    def _execute(
        self,
        mode: str,
        work: Callable[[Any], Any],
        *,
        retries: int = 3,
        timeout_seconds: int | None = None,
    ):
        last_error = None
        timeout_seconds = timeout_seconds or self.config.connection_timeout

        self._ensure_driver()
        self._assert_bolt_endpoint_reachable()

        for attempt in range(1, retries + 1):
            try:
                with self.driver.session(
                    database=self.config.database,
                    fetch_size=self.config.fetch_size,
                ) as session:

                    runner = (
                        session.execute_read
                        if mode == "read"
                        else session.execute_write
                    )

                    return runner(work)

            except (
                ServiceUnavailable,
                TransientError,
                SessionExpired,
                TimeoutError,
                Neo4jError,
            ) as exc:

                print("\nNeo4j Exception:")
                print(type(exc).__name__)
                print(exc)

                last_error = exc
                self.refresh()

                if attempt >= retries:
                    break

                time.sleep(min(2 ** (attempt - 1), 8))

        if last_error is None:
            raise RuntimeError("Neo4j execution failed.")

        raise last_error

    def _assert_bolt_endpoint_reachable(self) -> None:
        """Fail promptly when the configured Bolt endpoint is not running."""
        parsed = urlparse(self.config.uri)
        host = parsed.hostname
        if not host:
            raise ValueError(f"Invalid Neo4j URI: {self.config.uri}")

        port = parsed.port or 7687
        with socket.create_connection(
            (host, port), timeout=self.config.connection_timeout
        ):
            pass

    def execute_read(self, work, *, retries=1):
        return self._execute("read", work, retries=retries)

    def execute_write(self, work, *, retries=1):
        return self._execute("write", work, retries=retries)

    def ping(self):
        self._ensure_driver()

        def _work(tx):
            record = tx.run("RETURN 'OK' AS status").single()
            return record["status"]

        return self.execute_read(_work)
