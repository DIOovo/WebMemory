import json
import re

from webmemory.enrichment.metadata_extractor import KnowledgeMetadata
from webmemory.llm.provider import LLMProvider
from webmemory.memory.models import CleanPage


class LLMMetadataExtractor:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def extract(self, page: CleanPage, fallback: KnowledgeMetadata) -> KnowledgeMetadata:
        if not self.provider.is_configured():
            return fallback

        prompt = self._prompt(page, fallback)
        try:
            text = self.provider.generate(prompt)
            data = self._parse_json(text)
        except Exception:
            return fallback

        if not data:
            return fallback

        return KnowledgeMetadata(
            summary=self._string(data.get("summary")) or fallback.summary,
            tags=self._string_list(data.get("tags")) or fallback.tags,
            keywords=self._string_list(data.get("keywords")) or fallback.keywords,
            concepts=self._string_list(data.get("concepts")),
            learning_points=self._string_list(data.get("learning_points")),
            questions=self._string_list(data.get("questions")),
        )

    def _prompt(self, page: CleanPage, fallback: KnowledgeMetadata) -> str:
        content = page.clean_text[:8000]
        return f"""
You enrich saved web pages for a personal AI knowledge memory layer.

Return ONLY valid JSON. No markdown fences. No commentary.

Schema:
{{
  "summary": "one concise paragraph",
  "tags": ["short reusable tags"],
  "keywords": ["important search keywords"],
  "concepts": ["core concepts explained by the page"],
  "learning_points": ["useful durable takeaways"],
  "questions": ["questions this page can help answer later"]
}}

Page title: {page.title}
URL: {page.url}
Rule summary: {fallback.summary}
Rule tags: {fallback.tags}
Rule keywords: {fallback.keywords}

Content:
{content}
""".strip()

    def _parse_json(self, text: str) -> dict:
        raw = (text or "").strip()
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw)
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if not match:
                return {}
            parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else {}

    def _string(self, value: object) -> str:
        return value.strip() if isinstance(value, str) else ""

    def _string_list(self, value: object) -> list[str]:
        if not isinstance(value, list):
            return []
        out = []
        for item in value:
            if isinstance(item, str) and item.strip():
                text = item.strip()
                if text not in out:
                    out.append(text)
        return out[:16]
