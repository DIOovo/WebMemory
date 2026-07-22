PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS pages (
  id INTEGER PRIMARY KEY,
  url TEXT NOT NULL,
  canonical_url TEXT,
  title TEXT NOT NULL,
  domain TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_pages_url ON pages(url);
CREATE INDEX IF NOT EXISTS idx_pages_canonical_url ON pages(canonical_url);
CREATE INDEX IF NOT EXISTS idx_pages_domain ON pages(domain);

CREATE TABLE IF NOT EXISTS page_versions (
  id INTEGER PRIMARY KEY,
  page_id INTEGER NOT NULL,
  markdown TEXT NOT NULL,
  summary TEXT,
  tags_json TEXT DEFAULT '[]',
  keywords_json TEXT DEFAULT '[]',
  concepts_json TEXT DEFAULT '[]',
  learning_points_json TEXT DEFAULT '[]',
  questions_json TEXT DEFAULT '[]',
  content_hash TEXT NOT NULL,
  markdown_path TEXT NOT NULL,
  json_path TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(page_id) REFERENCES pages(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_page_versions_page_id ON page_versions(page_id);
CREATE INDEX IF NOT EXISTS idx_page_versions_content_hash ON page_versions(content_hash);

CREATE TABLE IF NOT EXISTS chunks (
  id INTEGER PRIMARY KEY,
  page_version_id INTEGER NOT NULL,
  chunk_index INTEGER NOT NULL,
  text TEXT NOT NULL,
  token_count INTEGER,
  created_at TEXT NOT NULL,
  FOREIGN KEY(page_version_id) REFERENCES page_versions(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_chunks_page_version_id ON chunks(page_version_id);

CREATE TABLE IF NOT EXISTS page_diffs (
  id INTEGER PRIMARY KEY,
  page_id INTEGER NOT NULL,
  old_version_id INTEGER NOT NULL,
  new_version_id INTEGER NOT NULL,
  added_text TEXT,
  removed_text TEXT,
  changed_summary TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY(page_id) REFERENCES pages(id) ON DELETE CASCADE,
  FOREIGN KEY(old_version_id) REFERENCES page_versions(id) ON DELETE CASCADE,
  FOREIGN KEY(new_version_id) REFERENCES page_versions(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_page_diffs_page_id ON page_diffs(page_id, created_at);
CREATE INDEX IF NOT EXISTS idx_page_diffs_new_version_id ON page_diffs(new_version_id);

CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts USING fts5(
  page_version_id UNINDEXED,
  page_id UNINDEXED,
  title,
  url,
  content
);

CREATE TABLE IF NOT EXISTS crawl_tasks (
  id INTEGER PRIMARY KEY,
  root_url TEXT NOT NULL,
  status TEXT NOT NULL,
  error TEXT DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_crawl_tasks_root_url ON crawl_tasks(root_url);
CREATE INDEX IF NOT EXISTS idx_crawl_tasks_status ON crawl_tasks(status);

CREATE TABLE IF NOT EXISTS crawled_pages (
  id INTEGER PRIMARY KEY,
  task_id INTEGER NOT NULL,
  url TEXT NOT NULL,
  title TEXT DEFAULT '',
  depth INTEGER NOT NULL DEFAULT 0,
  page_id INTEGER,
  status TEXT NOT NULL,
  error TEXT DEFAULT '',
  created_at TEXT NOT NULL,
  FOREIGN KEY(task_id) REFERENCES crawl_tasks(id) ON DELETE CASCADE,
  FOREIGN KEY(page_id) REFERENCES pages(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_crawled_pages_task_id ON crawled_pages(task_id);
CREATE INDEX IF NOT EXISTS idx_crawled_pages_url ON crawled_pages(url);
CREATE INDEX IF NOT EXISTS idx_crawled_pages_page_id ON crawled_pages(page_id);
