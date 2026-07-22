import json
import re
from pathlib import Path

from webmemory.core.paths import JSON_DIR, ensure_data_dirs
from webmemory.enrichment.metadata_extractor import KnowledgeMetadata
from webmemory.memory.models import CleanPage


class JsonGenerator:
    def build(self, page: CleanPage, metadata: KnowledgeMetadata | None = None) -> dict:
        enrichment = {
            "summary": metadata.summary if metadata else self._summary(page.clean_text),
            "keywords": metadata.keywords if metadata else [],
            "tags": metadata.tags if metadata else [],
            "concepts": metadata.concepts if metadata else [],
            "learning_points": metadata.learning_points if metadata else [],
            "questions": metadata.questions if metadata else [],
        }
        return {
            "title": page.title,
            "url": page.url,
            "metadata": {
                "canonical_url": page.canonical_url,
                "domain": page.domain,
                "created_at": page.created_at,
            },
            "content": {
                "markdown": page.markdown_content or page.clean_text,
                "plain_text": page.clean_text,
            },
            "sections": [
                {
                    "level": section.level,
                    "title": section.title,
                    "markdown": section.markdown,
                    "plain_text": section.plain_text,
                }
                for section in page.sections
            ],
            "code_blocks": [
                {
                    "language": code_block.language,
                    "code": code_block.code,
                }
                for code_block in page.code_blocks
            ],
            "links": [
                {
                    "text": link.text,
                    "url": link.url,
                }
                for link in page.links
            ],
            "images": [
                {
                    "alt": image.alt,
                    "src": image.src,
                    "title": image.title,
                }
                for image in page.images
            ],
            "enrichment": enrichment,
            "summary": enrichment["summary"],
            "keywords": enrichment["keywords"],
            "tags": enrichment["tags"],
            "concepts": enrichment["concepts"],
            "learning_points": enrichment["learning_points"],
            "questions": enrichment["questions"],
            "created_at": page.created_at,
        }

    def write(self, page: CleanPage, json_data: dict, content_hash: str) -> Path:
        ensure_data_dirs()
        filename = self._filename(page, content_hash, ".json")
        path = JSON_DIR / filename
        path.write_text(
            json.dumps(json_data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return path

    def _summary(self, text: str) -> str:
        first = " ".join(text.split())[:280]
        return first

    def _filename(self, page: CleanPage, content_hash: str, suffix: str) -> str:
        date = page.created_at[:10]
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", page.title.lower()).strip("-")[:80]
        if not slug:
            slug = "untitled"
        return f"{date}-{slug}-{content_hash[:10]}{suffix}"
