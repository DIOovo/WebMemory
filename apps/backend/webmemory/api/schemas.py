from pydantic import BaseModel, ConfigDict, Field


class SavePageRequest(BaseModel):
    url: str = Field(..., min_length=1)
    title: str = ""
    html: str = ""
    text: str = ""
    created_at: str | None = None


class SavePageResponse(BaseModel):
    success: bool
    page_id: int
    page_version_id: int
    markdown_path: str
    json_path: str
    already_saved: bool = False
    diff_id: int | None = None


class SearchResult(BaseModel):
    id: int
    page_version_id: int
    title: str
    url: str
    domain: str
    snippet: str
    markdown_path: str
    created_at: str


class SearchResponse(BaseModel):
    success: bool
    query: str
    results: list[SearchResult]


class MemoryListItem(BaseModel):
    id: int
    page_version_id: int
    title: str
    url: str
    domain: str
    created_at: str
    markdown_path: str
    json_path: str
    summary: str | None = ""
    tags: list[str] = []
    keywords: list[str] = []
    concepts: list[str] = []
    learning_points: list[str] = []
    questions: list[str] = []


class MemoryDetail(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    page_version_id: int
    title: str
    url: str
    domain: str
    markdown: str
    summary: str | None = ""
    tags: list[str] = []
    keywords: list[str] = []
    concepts: list[str] = []
    learning_points: list[str] = []
    questions: list[str] = []
    json_data: dict = Field(alias="json")
    markdown_path: str
    json_path: str
    created_at: str


class MemoryVersion(BaseModel):
    id: int
    page_id: int
    version: int
    summary: str | None = ""
    tags: list[str] = []
    keywords: list[str] = []
    concepts: list[str] = []
    learning_points: list[str] = []
    questions: list[str] = []
    content_hash: str
    markdown_path: str
    json_path: str
    created_at: str


class MemoryDiff(BaseModel):
    id: int
    page_id: int
    old_version_id: int
    new_version_id: int
    added_text: str | None = ""
    removed_text: str | None = ""
    changed_summary: str | None = ""
    created_at: str
