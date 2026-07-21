from urllib.parse import urlparse

from bs4 import BeautifulSoup

from webmemory.memory.models import CleanPage, RawPage
from webmemory.parser.html_cleaner import clean_html


class ReadabilityParser:
    def parse(self, raw_page: RawPage) -> CleanPage:
        html = raw_page.html or ""
        title = raw_page.title
        canonical_url = None
        clean_text = ""

        if html:
            title, canonical_url = self._metadata_from_html(html, fallback_title=title)
            clean_text = self._extract_with_trafilatura(html, raw_page.url)
            if not clean_text:
                clean_text = self._extract_with_bs4(html)

        if not clean_text:
            clean_text = raw_page.text

        clean_text = self._normalize_text(clean_text)
        if not clean_text:
            raise ValueError("No readable content found in page.")

        parsed = urlparse(raw_page.url)
        domain = parsed.netloc.lower()

        return CleanPage(
            title=title or raw_page.url,
            url=raw_page.url,
            canonical_url=canonical_url,
            domain=domain,
            clean_text=clean_text,
            created_at=raw_page.created_at,
        )

    def _metadata_from_html(self, html: str, fallback_title: str) -> tuple[str, str | None]:
        soup = BeautifulSoup(html, "html.parser")
        title = fallback_title
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        canonical = soup.find("link", rel=lambda value: value and "canonical" in value)
        canonical_url = canonical.get("href", "").strip() if canonical else None
        return title, canonical_url or None

    def _extract_with_trafilatura(self, html: str, url: str) -> str:
        try:
            import trafilatura

            extracted = trafilatura.extract(
                html,
                url=url,
                include_comments=False,
                include_tables=True,
                favor_precision=True,
            )
            return extracted or ""
        except Exception:
            return ""

    def _extract_with_bs4(self, html: str) -> str:
        cleaned = clean_html(html)
        soup = BeautifulSoup(cleaned, "html.parser")
        article = soup.find("article") or soup.find("main") or soup.body or soup
        return article.get_text("\n", strip=True)

    def _normalize_text(self, text: str) -> str:
        lines = [line.strip() for line in (text or "").splitlines()]
        meaningful = []
        seen = set()
        for line in lines:
            if not line:
                continue
            key = " ".join(line.lower().split())
            if key in seen:
                continue
            seen.add(key)
            meaningful.append(line)
        return "\n".join(meaningful)
