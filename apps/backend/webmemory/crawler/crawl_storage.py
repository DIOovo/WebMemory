import sqlite3
from pathlib import Path

from webmemory.crawler.crawl_models import SiteMap, SiteMapPage
from webmemory.storage.sqlite import SQLiteStorage, utcnow


class CrawlStorage:
    def __init__(self, db_path: Path | None = None) -> None:
        self.sqlite = SQLiteStorage(db_path) if db_path else SQLiteStorage()

    def init_db(self) -> None:
        self.sqlite.init_db()

    def connect(self) -> sqlite3.Connection:
        return self.sqlite.connect()

    def create_task(self, root_url: str) -> int:
        self.init_db()
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO crawl_tasks (root_url, status, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (root_url, "running", utcnow(), utcnow()),
            )
            conn.commit()
            return int(cur.lastrowid)

    def update_task_status(self, task_id: int, status: str, error: str = "") -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE crawl_tasks SET status=?, error=?, updated_at=? WHERE id=?",
                (status, error, utcnow(), task_id),
            )
            conn.commit()

    def save_crawled_page(
        self,
        task_id: int,
        url: str,
        title: str = "",
        depth: int = 0,
        page_id: int | None = None,
        status: str = "completed",
        error: str = "",
    ) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO crawled_pages
                (task_id, url, title, depth, page_id, status, error, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (task_id, url, title, depth, page_id, status, error, utcnow()),
            )
            conn.commit()
            return int(cur.lastrowid)

    def get_task(self, task_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT
                  t.id,
                  t.root_url,
                  t.status,
                  t.error,
                  t.created_at,
                  t.updated_at,
                  COUNT(cp.id) AS pages
                FROM crawl_tasks t
                LEFT JOIN crawled_pages cp ON cp.task_id = t.id AND cp.status = 'completed'
                WHERE t.id = ?
                GROUP BY t.id
                """,
                (task_id,),
            ).fetchone()
            return dict(row) if row else None

    def list_sites(self, limit: int = 100) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT
                  t.id,
                  t.root_url,
                  t.status,
                  t.error,
                  t.created_at,
                  t.updated_at,
                  COUNT(cp.id) AS pages
                FROM crawl_tasks t
                LEFT JOIN crawled_pages cp ON cp.task_id = t.id AND cp.status = 'completed'
                GROUP BY t.id
                ORDER BY t.created_at DESC, t.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_site_map(self, task_id: int) -> SiteMap | None:
        task = self.get_task(task_id)
        if task is None:
            return None

        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT title, url, depth, status, page_id
                FROM crawled_pages
                WHERE task_id = ?
                ORDER BY depth ASC, url ASC, id ASC
                """,
                (task_id,),
            ).fetchall()

        pages = [
            SiteMapPage(
                title=row["title"] or row["url"],
                url=row["url"],
                depth=int(row["depth"] or 0),
                status=row["status"],
                page_id=row["page_id"],
            )
            for row in rows
        ]
        return SiteMap(root_url=task["root_url"], total_pages=len(pages), pages=pages)
