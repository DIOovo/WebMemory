from fastapi import APIRouter, BackgroundTasks, HTTPException, Query

from webmemory.api.schemas import (
    CrawlRequest,
    CrawlStartResponse,
    CrawlTaskStatus,
    MemoryDetail,
    MemoryDiff,
    MemoryListItem,
    MemoryVersion,
    SavePageRequest,
    SavePageResponse,
    SearchResult,
    SiteMapPageResponse,
    SiteMapResponse,
)
from webmemory.crawler.crawler_service import CrawlerService
from webmemory.memory.page_memory_service import PageMemoryService
from webmemory.retrieval.search_service import SearchService
from webmemory.storage.sqlite import SQLiteStorage

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"ok": True, "service": "webmemory"}


@router.post("/save-page", response_model=SavePageResponse)
def save_page(payload: SavePageRequest) -> SavePageResponse:
    try:
        result = PageMemoryService().save_page(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to save page memory.") from exc
    return SavePageResponse(**result)


@router.get("/search", response_model=list[SearchResult])
def search(q: str = Query(..., min_length=1), limit: int = Query(10, ge=1, le=50)) -> list[SearchResult]:
    results = SearchService().search(q, limit=limit)
    return [SearchResult(**row) for row in results]


@router.get("/memories", response_model=list[MemoryListItem])
def list_memories(limit: int = Query(100, ge=1, le=500)) -> list[MemoryListItem]:
    rows = SQLiteStorage().list_memories(limit=limit)
    return [MemoryListItem(**row) for row in rows]


@router.get("/memories/{memory_id}", response_model=MemoryDetail)
def get_memory(memory_id: int) -> MemoryDetail:
    row = SQLiteStorage().get_memory(memory_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Memory not found.")
    return MemoryDetail(**row)


@router.get("/memories/{memory_id}/versions", response_model=list[MemoryVersion])
def list_versions(memory_id: int) -> list[MemoryVersion]:
    rows = SQLiteStorage().list_versions(memory_id)
    return [MemoryVersion(**row) for row in rows]


@router.get("/memories/{memory_id}/diff/latest", response_model=MemoryDiff | None)
def latest_diff(memory_id: int) -> MemoryDiff | None:
    row = SQLiteStorage().latest_diff(memory_id)
    return MemoryDiff(**row) if row else None


@router.post("/crawl", response_model=CrawlStartResponse)
def start_crawl(payload: CrawlRequest, background_tasks: BackgroundTasks) -> CrawlStartResponse:
    crawler = CrawlerService()
    try:
        task_id = crawler.start_crawl(
            payload.url,
            max_depth=payload.max_depth,
            max_pages=payload.max_pages,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    background_tasks.add_task(
        CrawlerService().crawl,
        task_id,
        payload.url,
        payload.max_depth,
        payload.max_pages,
    )
    return CrawlStartResponse(task_id=task_id, status="running")


@router.get("/crawl/{task_id}", response_model=CrawlTaskStatus)
def get_crawl_status(task_id: int) -> CrawlTaskStatus:
    row = CrawlerService().get_task(task_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Crawl task not found.")
    return CrawlTaskStatus(**row)


@router.get("/crawl/{task_id}/map", response_model=SiteMapResponse)
def get_crawl_map(task_id: int) -> SiteMapResponse:
    site_map = CrawlerService().get_map(task_id)
    if site_map is None:
        raise HTTPException(status_code=404, detail="Crawl task not found.")
    return SiteMapResponse(
        root=site_map.root_url,
        pages=[SiteMapPageResponse(**page.__dict__) for page in site_map.pages],
    )


@router.get("/sites", response_model=list[CrawlTaskStatus])
def list_sites(limit: int = Query(100, ge=1, le=500)) -> list[CrawlTaskStatus]:
    rows = CrawlerService().list_sites(limit=limit)
    return [CrawlTaskStatus(**row) for row in rows]
