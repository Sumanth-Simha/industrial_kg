from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from ollama import chat

from .config import LLMConfig


class ChatClient(Protocol):
    def generate(self, *, system_prompt: str, user_prompt: str) -> str:
        ...


@dataclass(frozen=True)
class LLMResponse:
    content: str
    raw_response: Any


class OpenAICompatibleClient:
    """
    Compatibility wrapper.

    The rest of the project still imports
    OpenAICompatibleClient, but internally this
    uses Ollama + Qwen.
    """

    def __init__(self, config: LLMConfig):
        self.config = config

    @property
    def enabled(self) -> bool:
        return self.config.enabled

    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> str:

        if not self.enabled:
            raise RuntimeError("LLM client is disabled.")

        prompt = f"""System:
{system_prompt}

User:
{user_prompt}
"""

        try:
            response = chat(
            model=self.config.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
        )

            content = response["message"]["content"].strip()

            print("\n========== RAW OLLAMA RESPONSE ==========")
            print(repr(content))
            print("=========================================\n")

            # Remove markdown fences if Qwen adds them
            content = (
                content.replace("```cypher", "")
                .replace("```", "")
                .strip()
            )

            return content

        except Exception as e:
            raise RuntimeError(f"Ollama request failed: {e}") from e
