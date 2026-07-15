from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any, Mapping

from .answer_generator import AnswerGenerator
from .config import load_settings
from .cypher_generator import CypherGenerator
from .graph_connection import GraphConnection
from .graph_retriever import GraphRetriever
from .query_validator import QueryValidator
from pprint import pprint

@dataclass(frozen=True)
class GraphRAGOutput:
    question: str
    generated_cypher: str
    graph_results: Mapping[str, Any]
    answer: str
    execution_time: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class GraphRAGPipeline:
    def __init__(
        self,
        connection: GraphConnection | None = None,
        retriever: GraphRetriever | None = None,
        cypher_generator: CypherGenerator | None = None,
        validator: QueryValidator | None = None,
        answer_generator: AnswerGenerator | None = None,
    ):
        self.settings = load_settings()
        self.connection = connection or GraphConnection(self.settings.neo4j)
        self.validator = validator or QueryValidator(schema=self.settings.schema, connection=self.connection)
        self.retriever = retriever or GraphRetriever(connection=self.connection, validator=self.validator)
        self.cypher_generator = cypher_generator or CypherGenerator(schema=self.settings.schema)
        self.answer_generator = answer_generator or AnswerGenerator(schema=self.settings.schema)

    def answer(self, question: str) -> dict[str, Any]:
        start = time.perf_counter()
        generated_cypher = self.cypher_generator.generate(question)
        validation = self.validator.validate(generated_cypher)

        attempts = 0
        while not validation.is_valid and attempts < max(self.settings.query.retry_count, 1):
            attempts += 1
            generated_cypher = self.cypher_generator.repair(question, generated_cypher, validation.errors)
            validation = self.validator.validate(generated_cypher)

        if not validation.is_valid:
            graph_results: dict[str, Any] = {"query": generated_cypher, "parameters": {}, "count": 0, "records": []}
            answer = (
                "The generated Cypher could not be validated against the current graph schema. "
                f"Errors: {'; '.join(validation.errors)}"
            )
            execution_time = time.perf_counter() - start
            return GraphRAGOutput(question, generated_cypher, graph_results, answer, execution_time).to_dict()

        try:
            print("\n================ EXECUTING CYPHER ================")
            print(validation.normalized_query)
            print("==================================================")
            graph_results = self.retriever.execute_cypher(validation.normalized_query)

            print("\n================ NEO4J RESULTS ================")
            print("Count:", graph_results["count"])
            print("Records:")
           
            pprint(graph_results["records"])
            print("==============================================\n")

        except Exception as exc:
            graph_results = {
                "query": validation.normalized_query,
                "parameters": {},
                "count": 0,
                "records": [],
            }
            answer = f"The graph query could not be executed safely: {exc}"
            execution_time = time.perf_counter() - start
            return GraphRAGOutput(
                question,
                validation.normalized_query,
                graph_results,
                answer,
                execution_time,
            ).to_dict()

        answer = self.answer_generator.generate(question, validation.normalized_query, graph_results)
        execution_time = time.perf_counter() - start

        return GraphRAGOutput(
            question=question,
            generated_cypher=validation.normalized_query,
            graph_results=graph_results,
            answer=answer,
            execution_time=execution_time,
        ).to_dict()

    def close(self) -> None:
        self.connection.close()
