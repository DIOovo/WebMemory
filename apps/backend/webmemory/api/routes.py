from fastapi import APIRouter, HTTPException, Query

from webmemory.api.schemas import MemoryDetail, MemoryDiff, MemoryListItem, MemoryVersion, SavePageRequest, SavePageResponse, SearchResult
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
