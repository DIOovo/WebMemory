import os

from webmemory.llm.provider import LLMProvider


class OpenAICompatibleProvider(LLMProvider):
    def is_configured(self) -> bool:
        return bool(os.getenv("OPENAI_API_KEY"))
