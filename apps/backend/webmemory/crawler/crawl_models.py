from dataclasses import dataclass, field


@dataclass(frozen=True)
class SiteCrawlTask:
    id: int
    root_url: str
    status: str
    created_at: str


@dataclass(frozen=True)
class CrawledPage:
    url: str
    title: str = ""
    depth: int = 0
    html_length: int = 0
    text_length: int = 0
    status: str = "pending"
    page_id: int | None = None
    error: str = ""
    created_at: str = ""


@dataclass(frozen=True)
class SiteMapPage:
    title: str
    url: str
    depth: int
    status: str
    page_id: int | None = None


@dataclass(frozen=True)
class SiteMap:
    root_url: str
    total_pages: int
    pages: list[SiteMapPage] = field(default_factory=list)

