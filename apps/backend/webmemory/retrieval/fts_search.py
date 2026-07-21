from webmemory.storage.sqlite import SQLiteStorage


class FTSSearch:
    def __init__(self) -> None:
        self.storage = SQLiteStorage()

    def search(self, query: str, limit: int = 10) -> list[dict]:
        return self.storage.search_memories(query, limit=limit)
