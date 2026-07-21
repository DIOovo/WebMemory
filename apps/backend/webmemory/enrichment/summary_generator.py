import re


class SummaryGenerator:
    def generate(self, text: str, max_sentences: int = 3, max_chars: int = 520) -> str:
        sentences = self._sentences(text)
        if not sentences:
            return ""
        summary = " ".join(sentences[:max_sentences])
        if len(summary) <= max_chars:
            return summary
        return summary[:max_chars].rsplit(" ", 1)[0].rstrip() + "..."

    def _sentences(self, text: str) -> list[str]:
        normalized = " ".join((text or "").split())
        if not normalized:
            return []

        parts = re.split(r"(?<=[.!?。！？])\s+", normalized)
        sentences = [part.strip() for part in parts if len(part.strip()) >= 20]
        if sentences:
            return sentences

        chunks = [chunk.strip() for chunk in re.split(r"[。\n]", text or "") if len(chunk.strip()) >= 12]
        return chunks or [normalized]
