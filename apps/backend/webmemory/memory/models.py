from dataclasses import dataclass, field


@dataclass(frozen=True)
class RawPage:
    url: str
    title: str
    html: str
    text: str
    created_at: str


@dataclass(frozen=True)
class DocumentSection:
    level: int
    title: str
    markdown: str
    plain_text: str


@dataclass(frozen=True)
class CodeBlock:
    language: str
    code: str


@dataclass(frozen=True)
class DocumentLink:
    text: str
    url: str


@dataclass(frozen=True)
class DocumentImage:
    alt: str
    src: str
    title: str = ""


@dataclass(frozen=True)
class CleanPage:
    title: str
    url: str
    canonical_url: str | None
    domain: str
    clean_text: str
    created_at: str
    markdown_content: str = ""
    sections: list[DocumentSection] = field(default_factory=list)
    code_blocks: list[CodeBlock] = field(default_factory=list)
    links: list[DocumentLink] = field(default_factory=list)
    images: list[DocumentImage] = field(default_factory=list)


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
