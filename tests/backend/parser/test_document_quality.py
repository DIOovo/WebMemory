from webmemory.generator.json_generator import JsonGenerator
from webmemory.generator.markdown_generator import MarkdownGenerator
from webmemory.memory.models import RawPage
from webmemory.parser.readability_parser import ReadabilityParser


def parse_html(html: str, url: str = "https://docs.example.com/guide"):
    return ReadabilityParser().parse(
        RawPage(
            url=url,
            title="Document",
            html=html,
            text="",
            created_at="2026-07-21T00:00:00+00:00",
        )
    )


def test_technical_document_preserves_markdown_semantics() -> None:
    html = """
    <html>
      <head><title>Kafka Producer Guide</title></head>
      <body>
        <main>
          <h1>Kafka Producer Guide</h1>
          <p>Use this guide to configure a producer.</p>
          <h2>Install</h2>
          <pre><code class="language-python">from kafka import KafkaProducer
producer = KafkaProducer()</code></pre>
          <ul>
            <li>Create a producer</li>
            <li>Send a message</li>
          </ul>
          <table>
            <tr><th>Setting</th><th>Value</th></tr>
            <tr><td>acks</td><td>all</td></tr>
          </table>
          <p>Read the <a href="/reference">reference</a>.</p>
          <img src="/producer.png" alt="producer diagram" />
        </main>
      </body>
    </html>
    """

    page = parse_html(html)
    markdown = MarkdownGenerator().render(page)
    json_data = JsonGenerator().build(page)

    assert "# Kafka Producer Guide" in markdown
    assert "## Install" in markdown
    assert "```python" in markdown
    assert "- Create a producer" in markdown
    assert "| Setting | Value |" in markdown
    assert "[reference](https://docs.example.com/reference)" in markdown
    assert "![producer diagram](https://docs.example.com/producer.png)" in markdown
    assert json_data["content"]["markdown"]
    assert json_data["content"]["plain_text"]
    assert json_data["sections"][0]["title"] == "Kafka Producer Guide"
    assert json_data["code_blocks"][0]["language"] == "python"
    assert json_data["links"][0]["url"] == "https://docs.example.com/reference"
    assert json_data["images"][0]["src"] == "https://docs.example.com/producer.png"


def test_blog_page_preserves_headings_lists_and_links() -> None:
    html = """
    <html>
      <head><title>Building WebMemory</title></head>
      <body>
        <article class="post-content">
          <h1>Building WebMemory</h1>
          <p>WebMemory turns pages into a personal knowledge memory layer.</p>
          <h2>Why local first matters</h2>
          <p>Local storage keeps the user's reading history private and portable.</p>
          <ol>
            <li>Capture the page</li>
            <li>Extract the document</li>
            <li>Search the knowledge</li>
          </ol>
          <p>See <a href="https://example.com/local-first">local-first notes</a>.</p>
        </article>
      </body>
    </html>
    """

    page = parse_html(html, url="https://stuwo.at/blog/webmemory")
    markdown = page.markdown_content

    assert "# Building WebMemory" in markdown
    assert "## Why local first matters" in markdown
    assert "1. Capture the page" in markdown
    assert "[local-first notes](https://example.com/local-first)" in markdown
    assert len(page.sections) >= 2


def test_github_readme_style_page_preserves_code_table_and_images() -> None:
    html = """
    <html>
      <head><title>README.md</title></head>
      <body>
        <article class="markdown-body entry-content">
          <h1>WebMemory</h1>
          <p><img src="https://img.shields.io/badge/status-mvp-blue" alt="status badge"></p>
          <h2>Quick start</h2>
          <pre><code class="language-bash">uvicorn webmemory.main:app --reload</code></pre>
          <h2>Features</h2>
          <ul>
            <li>Markdown export</li>
            <li>JSON document schema</li>
          </ul>
          <table>
            <tr><th>Module</th><th>Status</th></tr>
            <tr><td>Parser</td><td>Ready</td></tr>
          </table>
        </article>
      </body>
    </html>
    """

    page = parse_html(html, url="https://github.com/example/webmemory")
    json_data = JsonGenerator().build(page)

    assert "```bash" in page.markdown_content
    assert "| Module | Status |" in page.markdown_content
    assert json_data["code_blocks"][0]["language"] == "bash"
    assert json_data["images"][0]["alt"] == "status badge"
    assert json_data["sections"][0]["title"] == "WebMemory"
