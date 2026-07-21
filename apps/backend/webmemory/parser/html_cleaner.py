from bs4 import BeautifulSoup

REMOVE_SELECTORS = [
    "script",
    "style",
    "noscript",
    "nav",
    "footer",
    "aside",
    "form",
    "iframe",
    "svg",
    "[role='navigation']",
    "[aria-label*='advertisement' i]",
    ".advertisement",
    ".ads",
    ".sidebar",
]


def clean_html(html: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    for selector in REMOVE_SELECTORS:
        for node in soup.select(selector):
            node.decompose()
    return str(soup)
