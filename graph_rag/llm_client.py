from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Protocol

from google import genai
from google.genai import types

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
    uses Google's official Gemini SDK.
    """

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = None

        if self.enabled:
            # The SDK timeout is expressed in milliseconds.  Without this,
            # a stalled upstream request can outlive the browser request.
            self.client = genai.Client(
                api_key=self.config.api_key,
                http_options=types.HttpOptions(
                    timeout=self.config.timeout_seconds * 1000
                ),
            )

    @property
    def enabled(self) -> bool:
        return (
            self.config.enabled
            and bool(self.config.api_key)
            and bool(self.config.model)
        )

    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> str:

        if not self.enabled:
            raise RuntimeError(
                "Gemini client is disabled or missing configuration."
            )

        last_exception = None

        for attempt in range(1, self.config.retry_count + 1):

            try:

                response = self.client.models.generate_content(
                    model=self.config.model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=self.config.temperature,
                        max_output_tokens=self.config.max_tokens,
                    ),
                )

                if response is None:
                    raise RuntimeError("Gemini returned no response.")

                if not getattr(response, "text", None):
                    raise RuntimeError("Gemini returned an empty response.")

                return response.text.strip()

            except Exception as e:

                last_exception = e
                message = str(e)

                # Retry only temporary server-side failures
                if any(x in message for x in ("503", "UNAVAILABLE", "429", "500")):

                    wait = min(2 ** attempt, 15)

                    print(
                        f"[Gemini Retry {attempt}/{self.config.retry_count}] "
                        f"Temporary server error. Retrying in {wait} seconds..."
                    )

                    time.sleep(wait)
                    continue

                raise RuntimeError(
                    f"Gemini request failed: {e}"
                ) from e

        raise RuntimeError(
            f"Gemini failed after 5 attempts.\n{last_exception}"
        )
