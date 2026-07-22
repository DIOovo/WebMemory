import logging
from dataclasses import dataclass
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from webmemory.memory.models import CleanPage, RawPage
from webmemory.parser.html_document import HtmlDocumentParser, SemanticDocument
from webmemory.parser.html_cleaner import clean_html

logger = logging.getLogger("uvicorn.error")


@dataclass(frozen=True)
class ExtractionCandidate:
    name: str
    text: str
    html: str = ""


class ReadabilityParser:
    MIN_EXTRACTED_CHARS = 500
    MIN_BODY_RATIO = 0.18

    def __init__(self) -> None:
        self.document_parser = HtmlDocumentParser()

    def parse(self, raw_page: RawPage) -> CleanPage:
        html = raw_page.html or ""
        title = raw_page.title
        canonical_url = None
        candidate = ExtractionCandidate(name="empty", text="")

        if html:
            title, canonical_url = self._metadata_from_html(html, fallback_title=title)
            candidate = self._extract_best_text(html, raw_page.url, raw_page.text)

        if not candidate.text and raw_page.text:
            candidate = ExtractionCandidate(name="body_text", text=raw_page.text)

        document = self._semantic_document(candidate, raw_page.url)
        clean_text = self._normalize_text(document.plain_text or candidate.text)
        logger.info(
            "Parser extraction lengths raw_html=%s body_text=%s extracted_text=%s extractor=%s",
            len(html),
            len(raw_page.text or ""),
            len(clean_text),
            candidate.name,
        )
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
            markdown_content=document.markdown,
            sections=document.sections,
            code_blocks=document.code_blocks,
            links=document.links,
            images=document.images,
        )

    def _metadata_from_html(self, html: str, fallback_title: str) -> tuple[str, str | None]:
        soup = BeautifulSoup(html, "html.parser")
        title = fallback_title
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        canonical = soup.find("link", rel=lambda value: value and "canonical" in value)
        canonical_url = canonical.get("href", "").strip() if canonical else None
        return title, canonical_url or None

    def _extract_best_text(self, html: str, url: str, body_text: str) -> ExtractionCandidate:
        candidates = [
            self._as_candidate(self._extract_with_readability(html), "readability"),
            ExtractionCandidate("trafilatura", self._extract_with_trafilatura(html, url)),
            self._as_candidate(self._extract_with_bs4(html), "beautifulsoup"),
            ExtractionCandidate("body_text", body_text or ""),
        ]

        normalized_candidates = [
            ExtractionCandidate(candidate.name, self._normalize_text(candidate.text), candidate.html)
            for candidate in candidates
            if candidate.text
        ]
        body_len = len(self._normalize_text(body_text or ""))

        good_candidates = [
            candidate for candidate in normalized_candidates if self._is_good_enough(candidate.text, body_len)
        ]
        if good_candidates:
            return max(good_candidates, key=self._candidate_score)

        if normalized_candidates:
            return max(normalized_candidates, key=self._candidate_score)
        return ExtractionCandidate("empty", "")

    def _as_candidate(self, value: ExtractionCandidate | str, name: str) -> ExtractionCandidate:
        if isinstance(value, ExtractionCandidate):
            return value
        return ExtractionCandidate(name, value or "")

    def _extract_with_readability(self, html: str) -> ExtractionCandidate:
        try:
            from readability import Document

            document = Document(html)
            summary_html = document.summary(html_partial=True)
            semantic_document = self.document_parser.parse(summary_html or "", "")
            return ExtractionCandidate(
                name="readability",
                text=semantic_document.plain_text,
                html=summary_html or "",
            )
        except Exception:
            return ExtractionCandidate("readability", "")

    def _extract_with_trafilatura(self, html: str, url: str) -> str:
        try:
            import trafilatura

            extracted = trafilatura.extract(
                html,
                url=url,
                include_comments=False,
                include_tables=True,
                favor_recall=True,
            )
            return extracted or ""
        except Exception:
            return ""

    def _extract_with_bs4(self, html: str) -> ExtractionCandidate:
        cleaned = clean_html(html)
        soup = BeautifulSoup(cleaned, "html.parser")
        containers = self._content_containers(soup)
        best = max(containers, key=self._content_score, default=soup.body or soup)
        best_html = str(best)
        semantic_document = self.document_parser.parse(best_html, "")
        return ExtractionCandidate(
            name="beautifulsoup",
            text=semantic_document.plain_text,
            html=best_html,
        )

    def _content_containers(self, soup: BeautifulSoup) -> list:
        selectors = [
            "article",
            "main",
            "[role='main']",
            ".post-content",
            ".entry-content",
            ".article-content",
            ".blog-post",
            ".post",
            ".content",
            "#content",
        ]
        containers = []
        for selector in selectors:
            containers.extend(soup.select(selector))
        if soup.body:
            containers.append(soup.body)
        return containers or [soup]

    def _content_score(self, node) -> int:
        text = node.get_text("\n", strip=True)
        paragraphs = node.find_all(["p", "li", "pre", "blockquote"])
        headings = node.find_all(["h1", "h2", "h3"])
        links = node.find_all("a")
        link_text_len = sum(len(link.get_text(" ", strip=True)) for link in links)
        text_len = len(text)
        return text_len + len(paragraphs) * 80 + len(headings) * 40 - link_text_len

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

    def _is_good_enough(self, text: str, body_len: int) -> bool:
        text_len = len(text or "")
        if text_len >= self.MIN_EXTRACTED_CHARS:
            return True
        if body_len and text_len >= body_len * self.MIN_BODY_RATIO:
            return True
        return False

    def _candidate_score(self, candidate: ExtractionCandidate) -> int:
        score = len(candidate.text or "")
        if candidate.html:
            soup = BeautifulSoup(candidate.html, "html.parser")
            score += len(soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])) * 300
            score += len(soup.find_all("pre")) * 450
            score += len(soup.find_all(["ul", "ol"])) * 220
            score += len(soup.find_all("table")) * 350
            score += len(soup.find_all("a")) * 120
            score += len(soup.find_all("img")) * 180
        if candidate.name == "body_text":
            score -= 100
        return score

    def _semantic_document(self, candidate: ExtractionCandidate, url: str) -> SemanticDocument:
        if candidate.html:
            document = self.document_parser.parse(candidate.html, url)
            if document.plain_text:
                return document
        markdown = candidate.text or ""
        return SemanticDocument(
            markdown=markdown,
            plain_text=markdown,
            sections=[],
            code_blocks=[],
            links=[],
            images=[],
        )
