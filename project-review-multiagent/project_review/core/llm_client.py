"""LLM 客户端 —— OpenAI 兼容 API 的客户端封装."""

import os
import json
import re
import time
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


@dataclass
class LLMConfig:
    """LLM 配置，从环境变量读取."""

    api_base: str = field(default_factory=lambda: os.environ.get(
        "LLM_API_BASE", os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1"),
    ))
    api_key: str = field(default_factory=lambda: os.environ.get(
        "LLM_API_KEY", os.environ.get("OPENAI_API_KEY", ""),
    ))
    model: str = field(default_factory=lambda: os.environ.get(
        "LLM_MODEL", os.environ.get("OPENAI_MODEL", "gpt-4o"),
    ))
    temperature: float = field(default_factory=lambda: float(
        os.environ.get("LLM_TEMPERATURE", "0.3")
    ))
    max_tokens: int = field(default_factory=lambda: int(
        os.environ.get("LLM_MAX_TOKENS", "4096")
    ))
    timeout: int = field(default_factory=lambda: int(
        os.environ.get("LLM_TIMEOUT", "120")
    ))
    max_retries: int = field(default_factory=lambda: int(
        os.environ.get("LLM_MAX_RETRIES", "3")
    ))
    retry_delay: float = field(default_factory=lambda: float(
        os.environ.get("LLM_RETRY_DELAY", "2.0")
    ))


class LLMClient:
    """OpenAI 兼容 API 的 LLM 客户端."""

    def __init__(self, config: LLMConfig | None = None):
        self._config = config or LLMConfig()
        self._client: Any = None
        if HAS_OPENAI and self._config.api_key:
            try:
                self._client = openai.OpenAI(
                    api_key=self._config.api_key,
                    base_url=self._config.api_base,
                    timeout=self._config.timeout,
                )
            except Exception as e:
                logger.warning("Failed to initialize OpenAI client: %s", e)
                self._client = None

    @property
    def available(self) -> bool:
        return HAS_OPENAI and self._client is not None

    def chat(self, messages, system_prompt=None, temperature=None, max_tokens=None):
        """调用 LLM 聊天接口，内置重试逻辑."""
        if not self.available:
            return None
        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)
        temp = temperature if temperature is not None else self._config.temperature
        max_tok = max_tokens if max_tokens is not None else self._config.max_tokens
        last_error = None
        for attempt in range(self._config.max_retries):
            try:
                response = self._client.chat.completions.create(
                    model=self._config.model,
                    messages=full_messages,
                    temperature=temp,
                    max_tokens=max_tok,
                )
                content = response.choices[0].message.content
                return content.strip() if content else None
            except Exception as e:
                last_error = e
                logger.warning("LLM chat attempt %d/%d failed: %s", attempt + 1, self._config.max_retries, e)
                if attempt < self._config.max_retries - 1:
                    time.sleep(self._config.retry_delay * (attempt + 1))
        logger.error("LLM chat failed after %d retries: %s", self._config.max_retries, last_error)
        return None

    def chat_json(self, messages, system_prompt=None, temperature=None, max_tokens=None):
        """调用 LLM 并解析 JSON 响应."""
        raw = self.chat(messages=messages, system_prompt=system_prompt, temperature=temperature, max_tokens=max_tokens)
        if raw is None:
            return None
        return self._parse_json_response(raw)

    @staticmethod
    def _parse_json_response(raw: str):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
        json_block = re.compile(r"```(?:json)?\s*\n?(.*?)\n?```", re.DOTALL)
        for match in json_block.findall(raw):
            try:
                return json.loads(match.strip())
            except json.JSONDecodeError:
                continue
        brace = re.compile(r"(\{.*\}|\[.*\])", re.DOTALL)
        for match in brace.findall(raw):
            try:
                return json.loads(match.strip())
            except json.JSONDecodeError:
                continue
        logger.warning("Failed to parse JSON from LLM response: %s", raw[:500])
        return None


_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def llm_available() -> bool:
    return get_llm_client().available