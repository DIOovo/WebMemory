from webmemory.memory.models import PageChunk


class Chunker:
    def __init__(self, max_chars: int = 1800, overlap: int = 180) -> None:
        self.max_chars = max_chars
        self.overlap = overlap

    def split(self, text: str) -> list[PageChunk]:
        clean = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if not clean:
            return []

        chunks: list[PageChunk] = []
        start = 0
        while start < len(clean):
            end = min(start + self.max_chars, len(clean))
            chunk_text = clean[start:end].strip()
            if chunk_text:
                chunks.append(
                    PageChunk(
                        chunk_index=len(chunks),
                        text=chunk_text,
                        token_count=max(1, len(chunk_text) // 4),
                    )
                )
            if end == len(clean):
                break
            start = max(end - self.overlap, start + 1)
        return chunks
