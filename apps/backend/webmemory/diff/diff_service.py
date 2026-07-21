from webmemory.diff.diff_engine import DiffEngine
from webmemory.storage.sqlite import SQLiteStorage


class DiffService:
    def __init__(self) -> None:
        self.engine = DiffEngine()
        self.storage = SQLiteStorage()

    def create_diff(self, page_id: int, old_version: dict, new_version: dict) -> int:
        diff = self.engine.compare(old_version.get("markdown", ""), new_version.get("markdown", ""))
        return self.storage.save_page_diff(
            page_id=page_id,
            old_version_id=old_version["id"],
            new_version_id=new_version["id"],
            added_text=diff["added_text"],
            removed_text=diff["removed_text"],
            changed_summary=diff["changed_summary"],
        )
