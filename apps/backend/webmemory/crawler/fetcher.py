from dataclasses import dataclass

import requests


@dataclass(frozen=True)
class FetchResult:
    url: str
    html: str
    status_code: int
    content_type: str


class PageFetcher:
    def __init__(self, timeout: float = 12.0) -> None:
        self.timeout = timeout
        self.headers = {
            "User-Agent": "WebMemory/0.1 local knowledge crawler",
            "Accept": "text/html,application/xhtml+xml",
        }

    def fetch(self, url: str) -> FetchResult:
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(str(exc)) from exc

        content_type = response.headers.get("content-type", "")
        if "html" not in content_type.lower():
            raise RuntimeError(f"Unsupported content type: {content_type or 'unknown'}")

        return FetchResult(
            url=response.url,
            html=response.text,
            status_code=response.status_code,
            content_type=content_type,
        )

