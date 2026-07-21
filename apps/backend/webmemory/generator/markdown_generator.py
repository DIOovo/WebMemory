import re
from pathlib import Path

from webmemory.core.paths import MARKDOWN_DIR, ensure_data_dirs
from webmemory.enrichment.metadata_extractor import KnowledgeMetadata
from webmemory.memory.models import CleanPage


class MarkdownGenerator:
    def render(self, page: CleanPage, metadata: KnowledgeMetadata | None = None) -> str:
        tags = metadata.tags if metadata else ["webmemory"]
        summary = metadata.summary if metadata else ""
        return (
            f"# {page.title}\n\n"
            f"Source:\n{page.url}\n\n"
            f"Created:\n{page.created_at}\n\n"
            f"## Summary\n\n{summary}\n\n"
            "## Content\n\n"
            f"{page.clean_text}\n\n"
            "---\n\n"
            "## Tags\n\n"
            + "".join(f"- {tag}\n" for tag in tags)
        )

    def write(self, page: CleanPage, markdown: str, content_hash: str) -> Path:
        ensure_data_dirs()
        filename = self._filename(page, content_hash, ".md")
        path = MARKDOWN_DIR / filename
        path.write_text(markdown, encoding="utf-8")
        return path

    def _filename(self, page: CleanPage, content_hash: str, suffix: str) -> str:
        date = page.created_at[:10]
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", page.title.lower()).strip("-")[:80]
        if not slug:
            slug = "untitled"
        return f"{date}-{slug}-{content_hash[:10]}{suffix}"
