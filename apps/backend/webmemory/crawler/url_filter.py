from urllib.parse import urlparse


class UrlFilter:
    BLOCKED_EXTENSIONS = {
        ".7z",
        ".avi",
        ".css",
        ".csv",
        ".doc",
        ".docx",
        ".gif",
        ".gz",
        ".ico",
        ".jpeg",
        ".jpg",
        ".js",
        ".json",
        ".mp3",
        ".mp4",
        ".pdf",
        ".png",
        ".ppt",
        ".pptx",
        ".rar",
        ".rss",
        ".svg",
        ".tar",
        ".tgz",
        ".webm",
        ".webp",
        ".xls",
        ".xlsx",
        ".xml",
        ".zip",
    }

    def __init__(self, root_url: str, max_depth: int = 3, max_pages: int = 100) -> None:
        self.root_url = root_url
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.root_domain = urlparse(root_url).netloc.lower()

    def allowed(self, url: str, depth: int, seen_count: int) -> bool:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            return False
        if parsed.netloc.lower() != self.root_domain:
            return False
        if depth > self.max_depth:
            return False
        if seen_count >= self.max_pages:
            return False
        path = parsed.path.lower()
        return not any(path.endswith(extension) for extension in self.BLOCKED_EXTENSIONS)

