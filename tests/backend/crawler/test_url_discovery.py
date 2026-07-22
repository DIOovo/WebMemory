from webmemory.crawler.url_discovery import UrlDiscovery


def test_discovery_normalizes_relative_absolute_and_fragments() -> None:
    html = """
    <a href="/docs/tutorial/#install">Tutorial</a>
    <a href="https://example.com/docs/tutorial/">Duplicate</a>
    <a href="../reference">Reference</a>
    <a href="mailto:hello@example.com">Email</a>
    """

    urls = UrlDiscovery().discover(html, "https://example.com/docs/intro")

    assert "https://example.com/docs/tutorial" in urls
    assert "https://example.com/reference" in urls
    assert all("mailto:" not in url for url in urls)
    assert len(urls) == 2

