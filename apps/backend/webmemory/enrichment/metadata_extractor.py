from dataclasses import dataclass

from webmemory.enrichment.keyword_extractor import KeywordExtractor
from webmemory.enrichment.summary_generator import SummaryGenerator
from webmemory.enrichment.tag_classifier import TagClassifier
from webmemory.memory.models import CleanPage


@dataclass(frozen=True)
class KnowledgeMetadata:
    summary: str
    keywords: list[str]
    tags: list[str]


class MetadataExtractor:
    def __init__(self) -> None:
        self.keyword_extractor = KeywordExtractor()
        self.tag_classifier = TagClassifier()
        self.summary_generator = SummaryGenerator()

    def extract(self, page: CleanPage) -> KnowledgeMetadata:
        keywords = self.keyword_extractor.extract(page.clean_text)
        tags = self.tag_classifier.classify(page.title, keywords)
        summary = self.summary_generator.generate(page.clean_text)
        return KnowledgeMetadata(summary=summary, keywords=keywords, tags=tags)
