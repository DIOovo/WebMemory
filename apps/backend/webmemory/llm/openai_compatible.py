import json
import urllib.error
import urllib.request

from webmemory.core.config import settings
from webmemory.llm.provider import LLMProvider


class OpenAICompatibleProvider(LLMProvider):
    def is_configured(self) -> bool:
        return bool(settings.openai_api_key and settings.model)

    def generate(self, prompt: str) -> str:
        if not self.is_configured():
            raise RuntimeError("OpenAI-compatible provider is not configured.")

        base_url = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
        payload = {
            "model": settings.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You output strict JSON for knowledge enrichment.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.2,
        }
        request = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.openai_api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError("LLM request failed.") from exc

        try:
            return body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("LLM response was missing message content.") from exc
