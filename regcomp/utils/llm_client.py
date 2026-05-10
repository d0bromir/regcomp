"""
Dual-backend LLM client: Anthropic Claude (default) or OpenAI-compatible.

Backend selection is automatic based on the model name:
  - Any model starting with "claude-" → Anthropic SDK
  - Everything else                   → OpenAI SDK (including Ollama)

Configure via environment variables:
  ANTHROPIC_API_KEY     — Anthropic API key  (Claude models)
  OPENAI_API_KEY        — OpenAI API key     (GPT / Ollama models)
  REGCOMP_LLM_BASE_URL  — override base URL  (Ollama: http://localhost:11434/v1)

Usage:
    # Claude (default — best results for regulatory analysis)
    client = LLMClient()  # uses claude-sonnet-4-5
    text   = client.chat([{"role": "user", "content": "Hello"}])
    obj    = client.chat_json([{"role": "user", "content": "Return JSON"}],
                               system="You always output valid JSON.")

    # OpenAI / Ollama
    client = LLMClient(model="gpt-4o")
    client = LLMClient(model="llama3.1:70b",
                       base_url="http://localhost:11434/v1")
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

# Default: Claude Sonnet 4.5 — best recall on regulatory extraction tasks.
_DEFAULT_MODEL   = "claude-sonnet-4-5"
_DEFAULT_TIMEOUT = 120.0   # seconds per API call
_MAX_TOKENS      = 4096


def _is_claude(model: str) -> bool:
    return model.startswith("claude-")


class _AnthropicBackend:
    """Thin wrapper around the Anthropic Messages API."""

    def __init__(
        self,
        model: str,
        api_key: Optional[str],
        temperature: float,
        max_tokens: int,
        timeout: float,
    ) -> None:
        try:
            import anthropic
        except ImportError as exc:
            raise ImportError(
                "anthropic package required for Claude models: "
                "pip install anthropic"
            ) from exc

        resolved_key = api_key or os.environ.get("ANTHROPIC_API_KEY") or ""
        self._client     = anthropic.Anthropic(api_key=resolved_key,
                                               timeout=timeout)
        self.model       = model
        self.temperature = temperature
        self.max_tokens  = max_tokens

    def chat(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str],
    ) -> str:
        # Anthropic passes system separately; filter it from the messages list.
        user_messages = [m for m in messages if m["role"] != "system"]
        kwargs: Dict[str, Any] = {
            "model":       self.model,
            "max_tokens":  self.max_tokens,
            "temperature": self.temperature,
            "messages":    user_messages,
        }
        if system:
            kwargs["system"] = system

        response = self._client.messages.create(**kwargs)
        return response.content[0].text

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str],
    ) -> Any:
        # Append a JSON reminder to the system prompt because Anthropic
        # does not have a dedicated JSON-mode parameter.
        json_system = (
            (system or "") +
            "\n\nIMPORTANT: Your entire response must be valid JSON and "
            "nothing else. Do not include markdown code fences."
        ).strip()
        raw = self.chat(messages, system=json_system)
        # Strip accidental markdown fences that some models emit.
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        return json.loads(raw)


class _OpenAIBackend:
    """Thin wrapper around the OpenAI Chat Completions API (and Ollama)."""

    def __init__(
        self,
        model: str,
        api_key: Optional[str],
        base_url: Optional[str],
        temperature: float,
        max_tokens: int,
        timeout: float,
    ) -> None:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError(
                "openai package required: pip install openai"
            ) from exc

        resolved_key = (
            api_key
            or os.environ.get("OPENAI_API_KEY")
            or "ollama"   # Ollama accepts any non-empty string
        )
        resolved_url = base_url or os.environ.get("REGCOMP_LLM_BASE_URL")
        self._client     = OpenAI(api_key=resolved_key, base_url=resolved_url,
                                  timeout=timeout)
        self.model       = model
        self.temperature = temperature
        self.max_tokens  = max_tokens

    def chat(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str],
    ) -> str:
        full: List[Dict[str, str]] = []
        if system:
            full.append({"role": "system", "content": system})
        full.extend(messages)
        completion = self._client.chat.completions.create(
            model=self.model,
            messages=full,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return completion.choices[0].message.content or ""

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str],
    ) -> Any:
        full: List[Dict[str, str]] = []
        if system:
            full.append({"role": "system", "content": system})
        full.extend(messages)
        completion = self._client.chat.completions.create(
            model=self.model,
            messages=full,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            response_format={"type": "json_object"},
        )
        return json.loads(completion.choices[0].message.content or "{}")


class LLMClient:
    """
    Unified chat client.  Automatically picks the Anthropic backend for
    Claude models and the OpenAI backend for everything else.
    """

    def __init__(
        self,
        model: str = _DEFAULT_MODEL,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = _MAX_TOKENS,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> None:
        self.model = model
        if _is_claude(model):
            self._backend: _AnthropicBackend | _OpenAIBackend = _AnthropicBackend(
                model=model, api_key=api_key,
                temperature=temperature, max_tokens=max_tokens, timeout=timeout,
            )
        else:
            self._backend = _OpenAIBackend(
                model=model, api_key=api_key, base_url=base_url,
                temperature=temperature, max_tokens=max_tokens, timeout=timeout,
            )

    def chat(
        self,
        messages: List[Dict[str, str]],
        *,
        system: Optional[str] = None,
        response_format: Optional[Dict[str, str]] = None,  # ignored for Claude
    ) -> str:
        """Send a chat request; return the assistant content string."""
        return self._backend.chat(messages, system)

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        *,
        system: Optional[str] = None,
    ) -> Any:
        """Chat expecting a JSON response; return the parsed Python object."""
        return self._backend.chat_json(messages, system)
