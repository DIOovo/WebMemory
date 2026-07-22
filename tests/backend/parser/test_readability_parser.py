from webmemory.memory.models import RawPage
from webmemory.parser.readability_parser import ReadabilityParser


def test_parser_extracts_realistic_blog_article_body() -> None:
    article_paragraphs = "\n".join(
        f"<p>Paragraph {index}: WebMemory stores browser pages as durable knowledge assets "
        "for later retrieval, search, and personal AI memory workflows. This paragraph "
        "represents article content that should survive parser cleanup.</p>"
        for index in range(1, 14)
    )
    html = f"""
    <!doctype html>
    <html>
      <head>
        <title>Building a Local Knowledge Memory Layer</title>
        <link rel="canonical" href="https://stuwo.at/blog/webmemory-parser-quality" />
        <meta name="description" content="A short summary that must not replace the article body." />
      </head>
      <body>
        <nav>Home Archive Tags</nav>
        <main>
          <article class="post-content">
            <h1>Building a Local Knowledge Memory Layer</h1>
            {article_paragraphs}
          </article>
          <aside>Related links and newsletter signup</aside>
        </main>
        <footer>Copyright footer</footer>
      </body>
    </html>
    """
    raw_page = RawPage(
        url="https://stuwo.at/blog/webmemory-parser-quality",
        title="Fallback title",
        html=html,
        text="",
        created_at="2026-07-21T00:00:00+00:00",
    )

    clean_page = ReadabilityParser().parse(raw_page)

    assert len(clean_page.clean_text) > 500
    assert "Paragraph 12" in clean_page.clean_text
    assert "newsletter signup" not in clean_page.clean_text
    assert clean_page.canonical_url == "https://stuwo.at/blog/webmemory-parser-quality"


def test_parser_falls_back_to_body_text_when_extractors_return_short_summary() -> None:
    body_text = "\n".join(
        f"Kafka guide section {index}: producers, consumers, partitions, offsets, and broker "
        "coordination are explained with enough detail to be saved as a complete memory."
        for index in range(1, 12)
    )

    class ShortSummaryParser(ReadabilityParser):
        def _extract_with_readability(self, html: str) -> str:
            return "Only a short summary."

        def _extract_with_trafilatura(self, html: str, url: str) -> str:
            return "Only a short summary."

        def _extract_with_bs4(self, html: str) -> str:
            return "Only a short summary."

    raw_page = RawPage(
        url="https://stuwo.at/blog/kafka-guide",
        title="Kafka Guide",
        html="<html><head><title>Kafka Guide</title></head><body>Only a short summary.</body></html>",
        text=body_text,
        created_at="2026-07-21T00:00:00+00:00",
    )

    clean_page = ShortSummaryParser().parse(raw_page)

    assert len(clean_page.clean_text) > 500
    assert "Kafka guide section 10" in clean_page.clean_text
