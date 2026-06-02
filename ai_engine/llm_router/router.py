"""
LLM Router: Intelligent routing between Gemini, OpenAI, and Anthropic.
Supports cost-based routing, fallback on error, and token tracking.
"""
import time
from typing import Optional, Dict, Any
from enum import Enum
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

import httpx


class LLMProvider(str, Enum):
    GEMINI = "gemini"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


# Cost per 1M tokens (USD) — used for routing decisions
COST_TABLE = {
    "gemini-2.0-flash": {"input": 0.075, "output": 0.30},
    "gemini-1.5-pro": {"input": 3.50, "output": 10.50},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 5.0, "output": 15.0},
    "claude-haiku-3": {"input": 0.25, "output": 1.25},
    "claude-sonnet-3-5": {"input": 3.0, "output": 15.0},
}


class LLMRouter:
    """
    Routes LLM requests intelligently based on:
    - Task complexity (simple → cheap models, complex → premium)
    - Provider availability (fallback on failure)
    - Cost budget per channel
    """

    def __init__(self, settings):
        self.settings = settings
        self._client = httpx.AsyncClient(timeout=60.0)

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        task_type: str = "general",  # general | creative | seo | analysis
    ) -> Dict[str, Any]:
        """
        Main entry point. Returns:
        {
            "text": str,
            "provider": str,
            "model": str,
            "input_tokens": int,
            "output_tokens": int,
            "cost_usd": float,
            "latency_ms": float
        }
        """
        # Auto-select provider/model if not specified
        if not provider:
            provider, model = self._auto_select(task_type)
        elif not model:
            model = self._default_model(provider)

        start = time.perf_counter()
        
        try:
            result = await self._call_provider(
                provider=provider,
                model=model,
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )
        except Exception as e:
            logger.warning(f"Provider {provider} failed: {e}. Trying fallback...")
            # Fallback to alternative provider
            fallback_provider, fallback_model = self._get_fallback(provider)
            result = await self._call_provider(
                provider=fallback_provider,
                model=fallback_model,
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            result["used_fallback"] = True

        latency_ms = (time.perf_counter() - start) * 1000
        result["latency_ms"] = round(latency_ms, 2)

        # Calculate cost
        cost_info = COST_TABLE.get(result.get("model", ""), {"input": 0, "output": 0})
        result["cost_usd"] = round(
            (result.get("input_tokens", 0) * cost_info["input"] +
             result.get("output_tokens", 0) * cost_info["output"]) / 1_000_000,
            6
        )

        logger.info(
            f"LLM: {result['provider']}/{result['model']} | "
            f"{result.get('input_tokens', 0)}→{result.get('output_tokens', 0)} tokens | "
            f"${result['cost_usd']:.4f} | {latency_ms:.0f}ms"
        )
        return result

    def _auto_select(self, task_type: str) -> tuple[LLMProvider, str]:
        """Route based on task type."""
        routing_map = {
            "seo": (LLMProvider.GEMINI, "gemini-2.0-flash"),        # Fast + cheap for bulk SEO
            "creative": (LLMProvider.OPENAI, "gpt-4o-mini"),          # Good creativity/price
            "analysis": (LLMProvider.GEMINI, "gemini-1.5-pro"),       # Long context analysis
            "general": (LLMProvider.GEMINI, "gemini-2.0-flash"),      # Default: cheapest
        }
        return routing_map.get(task_type, (LLMProvider.GEMINI, "gemini-2.0-flash"))

    def _default_model(self, provider: LLMProvider) -> str:
        defaults = {
            LLMProvider.GEMINI: "gemini-2.0-flash",
            LLMProvider.OPENAI: "gpt-4o-mini",
            LLMProvider.ANTHROPIC: "claude-haiku-3",
        }
        return defaults[provider]

    def _get_fallback(self, failed_provider: LLMProvider) -> tuple[LLMProvider, str]:
        fallbacks = {
            LLMProvider.GEMINI: (LLMProvider.OPENAI, "gpt-4o-mini"),
            LLMProvider.OPENAI: (LLMProvider.GEMINI, "gemini-2.0-flash"),
            LLMProvider.ANTHROPIC: (LLMProvider.OPENAI, "gpt-4o-mini"),
        }
        return fallbacks[failed_provider]

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
    )
    async def _call_provider(
        self,
        provider: LLMProvider,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> Dict[str, Any]:
        if provider == LLMProvider.GEMINI:
            return await self._call_gemini(model, prompt, system_prompt, max_tokens, temperature)
        elif provider == LLMProvider.OPENAI:
            return await self._call_openai(model, prompt, system_prompt, max_tokens, temperature)
        elif provider == LLMProvider.ANTHROPIC:
            return await self._call_anthropic(model, prompt, system_prompt, max_tokens, temperature)
        raise ValueError(f"Unknown provider: {provider}")

    async def _call_gemini(self, model, prompt, system_prompt, max_tokens, temperature):
        api_key = self.settings.gemini_api_key
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": system_prompt}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I will follow these instructions."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": temperature,
            },
        }

        resp = await self._client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()

        candidate = data["candidates"][0]
        text = candidate["content"]["parts"][0]["text"]
        usage = data.get("usageMetadata", {})

        return {
            "text": text,
            "provider": "gemini",
            "model": model,
            "input_tokens": usage.get("promptTokenCount", 0),
            "output_tokens": usage.get("candidatesTokenCount", 0),
        }

    async def _call_openai(self, model, prompt, system_prompt, max_tokens, temperature):
        api_key = self.settings.openai_api_key
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        resp = await self._client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

        return {
            "text": data["choices"][0]["message"]["content"],
            "provider": "openai",
            "model": model,
            "input_tokens": data["usage"]["prompt_tokens"],
            "output_tokens": data["usage"]["completion_tokens"],
        }

    async def _call_anthropic(self, model, prompt, system_prompt, max_tokens, temperature):
        api_key = self.settings.anthropic_api_key
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            payload["system"] = system_prompt

        resp = await self._client.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

        return {
            "text": data["content"][0]["text"],
            "provider": "anthropic",
            "model": model,
            "input_tokens": data["usage"]["input_tokens"],
            "output_tokens": data["usage"]["output_tokens"],
        }

    async def close(self):
        await self._client.aclose()
