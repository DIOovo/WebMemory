from dataclasses import dataclass, field


@dataclass(frozen=True)
class RawPage:
    url: str
    title: str
    html: str
    text: str
    created_at: str


@dataclass(frozen=True)
class CleanPage:
    title: str
    url: str
    canonical_url: str | None
    domain: str
    clean_text: str
    created_at: str


@dataclass(frozen=True)
class PageChunk:
    chunk_index: int
    text: str
    token_count: int | None = None


@dataclass(frozen=True)
class PageMemory:
    clean_page: CleanPage
    markdown: str
    json_data: dict
    chunks: list[PageChunk] = field(default_factory=list)
    content_hash: str = ""
    markdown_path: str = ""
    json_path: str = ""
