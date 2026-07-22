from collections import deque
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from webmemory.api.schemas import SavePageRequest
from webmemory.crawler.crawl_models import SiteMap
from webmemory.crawler.crawl_storage import CrawlStorage
from webmemory.crawler.fetcher import PageFetcher
from webmemory.crawler.url_discovery import UrlDiscovery
from webmemory.crawler.url_filter import UrlFilter
from webmemory.memory.page_memory_service import PageMemoryService


class CrawlerService:
    def __init__(
        self,
        storage: CrawlStorage | None = None,
        fetcher: PageFetcher | None = None,
        page_memory_service: PageMemoryService | None = None,
    ) -> None:
        self.storage = storage or CrawlStorage()
        self.fetcher = fetcher or PageFetcher()
        self.discovery = UrlDiscovery()
        self.page_memory_service = page_memory_service or PageMemoryService()

    def start_crawl(self, root_url: str, max_depth: int = 3, max_pages: int = 100) -> int:
        normalized_root = self.discovery.normalize(root_url, root_url)
        if not normalized_root:
            raise ValueError("Valid website url is required")
        task_id = self.storage.create_task(normalized_root)
        return task_id

    def crawl(self, task_id: int, root_url: str, max_depth: int = 3, max_pages: int = 100) -> SiteMap:
        normalized_root = self.discovery.normalize(root_url, root_url)
        if not normalized_root:
            self.storage.update_task_status(task_id, "failed", "Valid website url is required")
            raise ValueError("Valid website url is required")

        url_filter = UrlFilter(normalized_root, max_depth=max_depth, max_pages=max_pages)
        queue: deque[tuple[str, int]] = deque([(normalized_root, 0)])
        visited: set[str] = set()

        try:
            while queue and len(visited) < max_pages:
                url, depth = queue.popleft()
                if url in visited:
                    continue
                if not url_filter.allowed(url, depth, len(visited)):
                    continue

                visited.add(url)
                try:
                    result = self.fetcher.fetch(url)
                    title = self._title_from_html(result.html) or result.url
                    page_result = self.page_memory_service.save_page(
                        SavePageRequest(
                            url=result.url,
                            title=title,
                            html=result.html,
                            text=self._body_text(result.html),
                            created_at=datetime.now(timezone.utc).isoformat(),
                        )
                    )
                    self.storage.save_crawled_page(
                        task_id=task_id,
                        url=result.url,
                        title=title,
                        depth=depth,
                        page_id=page_result["page_id"],
                        status="completed",
                    )

                    for discovered_url in self.discovery.discover(result.html, result.url):
                        if discovered_url not in visited and url_filter.allowed(
                            discovered_url, depth + 1, len(visited) + len(queue)
                        ):
                            queue.append((discovered_url, depth + 1))
                except Exception as exc:
                    self.storage.save_crawled_page(
                        task_id=task_id,
                        url=url,
                        title=url,
                        depth=depth,
                        status="failed",
                        error=str(exc)[:500],
                    )

            self.storage.update_task_status(task_id, "completed")
        except Exception as exc:
            self.storage.update_task_status(task_id, "failed", str(exc)[:500])
            raise

        site_map = self.storage.get_site_map(task_id)
        if site_map is None:
            raise ValueError("Crawl task not found")
        return site_map

    def get_task(self, task_id: int) -> dict | None:
        return self.storage.get_task(task_id)

    def get_map(self, task_id: int) -> SiteMap | None:
        return self.storage.get_site_map(task_id)

    def list_sites(self, limit: int = 100) -> list[dict]:
        return self.storage.list_sites(limit=limit)

    def _title_from_html(self, html: str) -> str:
        soup = BeautifulSoup(html or "", "html.parser")
        if soup.title and soup.title.string:
            return soup.title.string.strip()
        heading = soup.find("h1")
        return heading.get_text(" ", strip=True) if heading else ""

    def _body_text(self, html: str) -> str:
        soup = BeautifulSoup(html or "", "html.parser")
        return soup.body.get_text("\n", strip=True) if soup.body else soup.get_text("\n", strip=True)
