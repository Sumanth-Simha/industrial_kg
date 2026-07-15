from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from .config import GraphSchema, load_settings
from .llm_client import OpenAICompatibleClient
from .prompt_templates import ANSWER_SYSTEM_PROMPT, build_answer_prompt


class AnswerGenerator:
    def __init__(self, client: OpenAICompatibleClient | None = None, schema: GraphSchema | None = None):
        self.settings = load_settings()
        self.schema = schema or self.settings.schema
        self.client = client or OpenAICompatibleClient(self.settings.llm)

    def generate(
        self,
        question: str,
        cypher: str,
        graph_results: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    ) -> str:
        if self.client.enabled:
            prompt = build_answer_prompt(question, cypher, graph_results)
            try:
                return self.client.generate(system_prompt=ANSWER_SYSTEM_PROMPT, user_prompt=prompt).strip()
            except Exception as e:
                print("\n===== LLM ERROR =====")
                print(type(e).__name__)
                print(e)
                raise

        return self._fallback_answer(question, graph_results)

    def _fallback_answer(self, question: str, graph_results: Mapping[str, Any] | Sequence[Mapping[str, Any]]) -> str:
        if isinstance(graph_results, Mapping):
            records = list(graph_results.get("records", []))
            count = int(graph_results.get("count", len(records)))
        else:
            records = list(graph_results)
            count = len(records)

        if not records:
            return (
                f"No supporting evidence was found in the knowledge graph for: {question}. "
                "Confidence: low."
            )

        evidence = records[:3]
        evidence_text = json.dumps(evidence, indent=2, default=str)
        confidence = "high" if count >= 5 else "medium"

        return (
            f"I found {count} supporting graph record(s) for the question. "
            f"The strongest evidence is shown below. Confidence: {confidence}.\n\n"
            f"Evidence:\n{evidence_text}"
        )
