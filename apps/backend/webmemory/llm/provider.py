class LLMProvider:
    def is_configured(self) -> bool:
        return False

    def summarize(self, text: str) -> str | None:
        return None
