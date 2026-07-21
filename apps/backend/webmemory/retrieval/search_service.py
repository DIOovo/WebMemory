from webmemory.retrieval.fts_search import FTSSearch


class SearchService:
    def __init__(self) -> None:
        self.fts = FTSSearch()

    def search(self, query: str, limit: int = 10) -> list[dict]:
        clean_query = " ".join(query.split())
        if not clean_query:
            return []
        return self.fts.search(clean_query, limit=limit)
