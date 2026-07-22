from collections.abc import Iterable
from urllib.parse import urldefrag, urljoin, urlparse, urlunparse

from bs4 import BeautifulSoup


class UrlDiscovery:
    def discover(self, html: str, base_url: str) -> list[str]:
        soup = BeautifulSoup(html or "", "html.parser")
        urls = []
        seen = set()
        for link in soup.find_all("a", href=True):
            normalized = self.normalize(link.get("href", ""), base_url)
            if normalized and normalized not in seen:
                seen.add(normalized)
                urls.append(normalized)
        return urls

    def normalize_many(self, hrefs: Iterable[str], base_url: str) -> list[str]:
        urls = []
        seen = set()
        for href in hrefs:
            normalized = self.normalize(href, base_url)
            if normalized and normalized not in seen:
                seen.add(normalized)
                urls.append(normalized)
        return urls

    def normalize(self, href: str, base_url: str) -> str:
        href = (href or "").strip()
        if not href or href.startswith(("mailto:", "tel:", "javascript:")):
            return ""
        absolute = urljoin(base_url, href)
        absolute, _fragment = urldefrag(absolute)
        parsed = urlparse(absolute)
        if not parsed.scheme or not parsed.netloc:
            return ""
        path = parsed.path or "/"
        if path != "/" and path.endswith("/"):
            path = path.rstrip("/")
        normalized = parsed._replace(
            scheme=parsed.scheme.lower(),
            netloc=parsed.netloc.lower(),
            path=path,
        )
        return urlunparse(normalized)
