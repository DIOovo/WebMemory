from webmemory.crawler.url_filter import UrlFilter


def test_url_filter_allows_same_domain_html_within_limits() -> None:
    url_filter = UrlFilter("https://example.com/docs", max_depth=2, max_pages=10)

    assert url_filter.allowed("https://example.com/docs/tutorial", depth=1, seen_count=1)


def test_url_filter_blocks_external_static_and_too_deep_urls() -> None:
    url_filter = UrlFilter("https://example.com/docs", max_depth=2, max_pages=10)

    assert not url_filter.allowed("https://google.com/docs/tutorial", depth=1, seen_count=1)
    assert not url_filter.allowed("https://example.com/assets/logo.png", depth=1, seen_count=1)
    assert not url_filter.allowed("https://example.com/docs/deep/page", depth=3, seen_count=1)
    assert not url_filter.allowed("https://example.com/docs/overflow", depth=1, seen_count=10)
