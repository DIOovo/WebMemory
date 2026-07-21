import hashlib
from datetime import datetime, timezone

from webmemory.api.schemas import SavePageRequest
from webmemory.diff.diff_service import DiffService
from webmemory.enrichment.llm_metadata_extractor import LLMMetadataExtractor
from webmemory.enrichment.metadata_extractor import MetadataExtractor
from webmemory.generator.json_generator import JsonGenerator
from webmemory.generator.markdown_generator import MarkdownGenerator
from webmemory.memory.chunker import Chunker
from webmemory.memory.models import RawPage
from webmemory.parser.readability_parser import ReadabilityParser
from webmemory.llm.openai_compatible import OpenAICompatibleProvider
from webmemory.storage.sqlite import SQLiteStorage


class PageMemoryService:
    def __init__(self) -> None:
        self.parser = ReadabilityParser()
        self.markdown_generator = MarkdownGenerator()
        self.json_generator = JsonGenerator()
        self.metadata_extractor = MetadataExtractor()
        self.llm_metadata_extractor = LLMMetadataExtractor(OpenAICompatibleProvider())
        self.chunker = Chunker()
        self.storage = SQLiteStorage()
        self.diff_service = DiffService()

    def save_page(self, payload: SavePageRequest) -> dict:
        created_at = payload.created_at or datetime.now(timezone.utc).isoformat()
        raw_page = RawPage(
            url=payload.url.strip(),
            title=payload.title.strip(),
            html=payload.html or "",
            text=payload.text or "",
            created_at=created_at,
        )
        if not raw_page.url:
            raise ValueError("url is required")
        if not raw_page.html and not raw_page.text:
            raise ValueError("html or text is required")

        clean_page = self.parser.parse(raw_page)
        content_hash = hashlib.sha256(clean_page.clean_text.encode("utf-8")).hexdigest()
        self.storage.init_db()
        existing_page = self.storage.find_page(clean_page)
        page_id = self.storage.save_page(clean_page)
        old_version = self.storage.latest_version(page_id) if existing_page else None
        if old_version and old_version["content_hash"] == content_hash:
            return {
                "success": True,
                "page_id": page_id,
                "page_version_id": old_version["id"],
                "markdown_path": old_version["markdown_path"],
                "json_path": old_version["json_path"],
                "already_saved": True,
                "diff_id": None,
            }

        rule_metadata = self.metadata_extractor.extract(clean_page)
        metadata = self.llm_metadata_extractor.extract(clean_page, rule_metadata)
        markdown = self.markdown_generator.render(clean_page, metadata)
        json_data = self.json_generator.build(clean_page, metadata)
        chunks = self.chunker.split(clean_page.clean_text)

        markdown_path = self.markdown_generator.write(clean_page, markdown, content_hash)
        json_path = self.json_generator.write(clean_page, json_data, content_hash)

        version_id = self.storage.save_version(
            page_id=page_id,
            clean_page=clean_page,
            markdown=markdown,
            summary=metadata.summary,
            tags=metadata.tags,
            keywords=metadata.keywords,
            concepts=metadata.concepts or [],
            learning_points=metadata.learning_points or [],
            questions=metadata.questions or [],
            content_hash=content_hash,
            markdown_path=str(markdown_path),
            json_path=str(json_path),
        )
        self.storage.save_chunks(version_id, chunks)
        self.storage.index_page_version(page_id, version_id, clean_page)
        diff_id = None
        if old_version:
            new_version = self.storage.latest_version(page_id)
            if new_version:
                diff_id = self.diff_service.create_diff(page_id, old_version, new_version)

        return {
            "success": True,
            "page_id": page_id,
            "page_version_id": version_id,
            "markdown_path": str(markdown_path),
            "json_path": str(json_path),
            "already_saved": False,
            "diff_id": diff_id,
        }
