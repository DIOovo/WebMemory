import sqlite3
import json
from datetime import datetime, timezone
from pathlib import Path

from webmemory.core.paths import DB_PATH, ensure_data_dirs
from webmemory.memory.models import CleanPage, PageChunk


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class SQLiteStorage:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self.schema_path = Path(__file__).with_name("schema.sql")

    def connect(self) -> sqlite3.Connection:
        ensure_data_dirs()
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def init_db(self) -> None:
        ensure_data_dirs()
        with self.connect() as conn:
            conn.executescript(self.schema_path.read_text(encoding="utf-8"))
            self._migrate(conn)
            conn.commit()

    def _migrate(self, conn: sqlite3.Connection) -> None:
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(page_versions)").fetchall()}
        if "tags_json" not in cols:
            conn.execute("ALTER TABLE page_versions ADD COLUMN tags_json TEXT DEFAULT '[]'")
        if "keywords_json" not in cols:
            conn.execute("ALTER TABLE page_versions ADD COLUMN keywords_json TEXT DEFAULT '[]'")
        if "concepts_json" not in cols:
            conn.execute("ALTER TABLE page_versions ADD COLUMN concepts_json TEXT DEFAULT '[]'")
        if "learning_points_json" not in cols:
            conn.execute("ALTER TABLE page_versions ADD COLUMN learning_points_json TEXT DEFAULT '[]'")
        if "questions_json" not in cols:
            conn.execute("ALTER TABLE page_versions ADD COLUMN questions_json TEXT DEFAULT '[]'")

    def save_page(self, page: CleanPage) -> int:
        existing = self.find_page(page)
        if existing:
            self.update_page(existing["id"], page)
            return int(existing["id"])

        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO pages (url, canonical_url, title, domain, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (page.url, page.canonical_url, page.title, page.domain, page.created_at, page.created_at),
            )
            conn.commit()
            return int(cur.lastrowid)

    def find_page(self, page: CleanPage) -> dict | None:
        key_url = page.canonical_url or page.url
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, url, canonical_url, title, domain FROM pages "
                "WHERE canonical_url = ? OR url = ? ORDER BY id LIMIT 1",
                (key_url, page.url),
            ).fetchone()
            return dict(row) if row else None

    def update_page(self, page_id: int, page: CleanPage) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE pages SET title=?, canonical_url=?, domain=?, updated_at=? WHERE id=?",
                (page.title, page.canonical_url, page.domain, page.created_at, page_id),
            )
            conn.commit()

    def latest_version(self, page_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, page_id, markdown, summary, content_hash, markdown_path, json_path, created_at "
                "FROM page_versions WHERE page_id=? ORDER BY created_at DESC, id DESC LIMIT 1",
                (page_id,),
            ).fetchone()
            return dict(row) if row else None

    def save_version(
        self,
        page_id: int,
        clean_page: CleanPage,
        markdown: str,
        summary: str,
        tags: list[str],
        keywords: list[str],
        concepts: list[str],
        learning_points: list[str],
        questions: list[str],
        content_hash: str,
        markdown_path: str,
        json_path: str,
    ) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO page_versions "
                "(page_id, markdown, summary, tags_json, keywords_json, concepts_json, learning_points_json, questions_json, content_hash, markdown_path, json_path, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    page_id,
                    markdown,
                    summary,
                    json.dumps(tags, ensure_ascii=False),
                    json.dumps(keywords, ensure_ascii=False),
                    json.dumps(concepts, ensure_ascii=False),
                    json.dumps(learning_points, ensure_ascii=False),
                    json.dumps(questions, ensure_ascii=False),
                    content_hash,
                    markdown_path,
                    json_path,
                    clean_page.created_at,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def save_chunks(self, page_version_id: int, chunks: list[PageChunk]) -> None:
        if not chunks:
            return
        now = utcnow()
        with self.connect() as conn:
            conn.executemany(
                "INSERT INTO chunks (page_version_id, chunk_index, text, token_count, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                [
                    (page_version_id, chunk.chunk_index, chunk.text, chunk.token_count, now)
                    for chunk in chunks
                ],
            )
            conn.commit()

    def index_page_version(self, page_id: int, page_version_id: int, page: CleanPage) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO pages_fts (page_version_id, page_id, title, url, content) "
                "VALUES (?, ?, ?, ?, ?)",
                (page_version_id, page_id, page.title, page.url, page.clean_text),
            )
            conn.commit()

    def save_page_diff(
        self,
        page_id: int,
        old_version_id: int,
        new_version_id: int,
        added_text: str,
        removed_text: str,
        changed_summary: str,
    ) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO page_diffs "
                "(page_id, old_version_id, new_version_id, added_text, removed_text, changed_summary, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (page_id, old_version_id, new_version_id, added_text, removed_text, changed_summary, utcnow()),
            )
            conn.commit()
            return int(cur.lastrowid)

    def search(self, query: str, limit: int = 10) -> list[dict]:
        return self.search_memories(query, limit=limit)

    def search_memories(self, query: str, limit: int = 10) -> list[dict]:
        with self.connect() as conn:
            try:
                rows = conn.execute(
                    """
                    SELECT
                      p.id,
                      f.page_version_id,
                      p.title,
                      p.url,
                      p.domain,
                      snippet(pages_fts, 4, '[', ']', ' ... ', 32) AS snippet,
                      v.markdown_path,
                      v.created_at
                    FROM pages_fts f
                    JOIN pages p ON p.id = f.page_id
                    JOIN page_versions v ON v.id = f.page_version_id
                    WHERE pages_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                    """,
                    (self._fts_query(query), limit),
                ).fetchall()
            except sqlite3.OperationalError:
                return []
            return [dict(row) for row in rows]

    def list_memories(self, limit: int = 100) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT
                  p.id,
                  v.id AS page_version_id,
                  p.title,
                  p.url,
                  p.domain,
                  v.created_at,
                  v.markdown_path,
                  v.json_path,
                  v.tags_json,
                  v.keywords_json,
                  v.concepts_json,
                  v.learning_points_json,
                  v.questions_json,
                  COALESCE(v.summary, '') AS summary
                FROM page_versions v
                JOIN pages p ON p.id = v.page_id
                WHERE v.id = (
                  SELECT v2.id
                  FROM page_versions v2
                  WHERE v2.page_id = p.id
                  ORDER BY v2.created_at DESC, v2.id DESC
                  LIMIT 1
                )
                ORDER BY v.created_at DESC, v.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [self._decode_metadata(dict(row)) for row in rows]

    def get_memory(self, memory_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT
                  p.id,
                  v.id AS page_version_id,
                  p.title,
                  p.url,
                  p.domain,
                  v.markdown,
                  COALESCE(v.summary, '') AS summary,
                  v.tags_json,
                  v.keywords_json,
                  v.concepts_json,
                  v.learning_points_json,
                  v.questions_json,
                  v.markdown_path,
                  v.json_path,
                  v.created_at
                FROM pages p
                JOIN page_versions v ON v.page_id = p.id
                WHERE p.id = ?
                ORDER BY v.created_at DESC, v.id DESC
                LIMIT 1
                """,
                (memory_id,),
            ).fetchone()
            if row is None:
                return None
            data = dict(row)
            data["json"] = self._read_json_file(data["json_path"])
            data = self._decode_metadata(data)
            return data

    def list_versions(self, memory_id: int) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT
                  id,
                  page_id,
                  summary,
                  tags_json,
                  keywords_json,
                  concepts_json,
                  learning_points_json,
                  questions_json,
                  content_hash,
                  markdown_path,
                  json_path,
                  created_at
                FROM page_versions
                WHERE page_id = ?
                ORDER BY created_at ASC, id ASC
                """,
                (memory_id,),
            ).fetchall()
            out = []
            for index, row in enumerate(rows, start=1):
                data = self._decode_metadata(dict(row))
                data["version"] = index
                out.append(data)
            return out

    def latest_diff(self, memory_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT
                  id,
                  page_id,
                  old_version_id,
                  new_version_id,
                  added_text,
                  removed_text,
                  changed_summary,
                  created_at
                FROM page_diffs
                WHERE page_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT 1
                """,
                (memory_id,),
            ).fetchone()
            return dict(row) if row else None

    def _fts_query(self, query: str) -> str:
        terms = [term.replace('"', "") for term in query.split() if term.strip()]
        if not terms:
            return '""'
        return " OR ".join(f'"{term}"' for term in terms)

    def _read_json_file(self, path: str) -> dict:
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def _decode_metadata(self, row: dict) -> dict:
        row["tags"] = self._loads_list(row.pop("tags_json", "[]"))
        row["keywords"] = self._loads_list(row.pop("keywords_json", "[]"))
        row["concepts"] = self._loads_list(row.pop("concepts_json", "[]"))
        row["learning_points"] = self._loads_list(row.pop("learning_points_json", "[]"))
        row["questions"] = self._loads_list(row.pop("questions_json", "[]"))
        return row

    def _loads_list(self, value: str | None) -> list[str]:
        try:
            parsed = json.loads(value or "[]")
        except json.JSONDecodeError:
            return []
        return parsed if isinstance(parsed, list) else []
