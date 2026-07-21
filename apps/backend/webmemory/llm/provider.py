class LLMProvider:
    def is_configured(self) -> bool:
        return False

    def generate(self, prompt: str) -> str:
        raise NotImplementedError
