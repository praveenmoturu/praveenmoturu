"""LLM providers: Anthropic, any OpenAI-compatible endpoint, and an offline fallback."""

from __future__ import annotations

from typing import Protocol

import httpx

from .config import Settings

Message = dict[str, str]


class LLMError(RuntimeError):
    pass


class LLM(Protocol):
    name: str

    def complete(self, system: str, messages: list[Message]) -> str: ...


class OpenAIChat:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.name = f"openai:{settings.openai_model}"

    def complete(self, system: str, messages: list[Message]) -> str:
        s = self.settings
        payload = {
            "model": s.openai_model,
            "messages": [{"role": "system", "content": system}, *messages],
            "temperature": s.temperature,
            "max_tokens": s.max_tokens,
        }
        try:
            headers = {"Authorization": f"Bearer {s.openai_api_key}"} if s.openai_api_key else {}
            r = httpx.post(
                f"{s.openai_base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=120,
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"] or ""
        except (httpx.HTTPError, KeyError, IndexError) as e:
            raise LLMError(f"OpenAI request failed: {e}") from e


class AnthropicChat:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.name = f"anthropic:{settings.anthropic_model}"

    def complete(self, system: str, messages: list[Message]) -> str:
        s = self.settings
        payload = {
            "model": s.anthropic_model,
            "system": system,
            "messages": messages,
            "temperature": s.temperature,
            "max_tokens": s.max_tokens,
        }
        try:
            r = httpx.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": s.anthropic_api_key,
                    "anthropic-version": "2023-06-01",
                },
                json=payload,
                timeout=120,
            )
            r.raise_for_status()
            return "".join(b.get("text", "") for b in r.json()["content"] if b.get("type") == "text")
        except (httpx.HTTPError, KeyError) as e:
            raise LLMError(f"Anthropic request failed: {e}") from e


class OfflineLLM:
    """Marker provider: agents answer extractively from the knowledge base."""

    name = "offline"

    def complete(self, system: str, messages: list[Message]) -> str:
        raise LLMError("Offline provider does not generate text")


def build_llm(settings: Settings) -> LLM:
    provider = settings.provider
    if provider == "auto":
        if settings.anthropic_api_key:
            provider = "anthropic"
        elif settings.openai_api_key:
            provider = "openai"
        else:
            provider = "offline"
    if provider == "anthropic":
        return AnthropicChat(settings)
    if provider == "openai":
        return OpenAIChat(settings)
    if provider == "offline":
        return OfflineLLM()
    raise ValueError(f"Unknown AIFD_PROVIDER: {settings.provider}")
