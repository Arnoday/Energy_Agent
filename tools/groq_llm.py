import os
import json
import requests
import asyncio


class GroqLLM:
    """Minimal LLM wrapper that calls Groq's OpenAI-compatible chat completions endpoint.

    Provides synchronous `call()` and async `acall()` used by CrewAI.
    """

    def __init__(self, api_key: str, model: str | None = None, base_url: str = "https://api.groq.com/openai/v1"):
        self.api_key = api_key
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.base_url = base_url.rstrip("/")

    def _request(self, messages, max_tokens: int | None = None, **kwargs):
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": self.model, "messages": messages}
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def call(self, messages, tools=None, callbacks=None, available_functions=None, **kwargs):
        # messages is expected to be a list of dicts: {role, content}
        max_tokens = kwargs.get("max_tokens")
        data = self._request(messages, max_tokens=max_tokens)
        try:
            return data["choices"][0]["message"]["content"]
        except Exception:
            return json.dumps(data)

    async def acall(self, messages, **kwargs):
        return await asyncio.to_thread(self.call, messages, **kwargs)
