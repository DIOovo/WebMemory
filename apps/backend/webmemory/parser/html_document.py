import re
from dataclasses import dataclass, field
from urllib.parse import urljoin

from bs4 import BeautifulSoup, NavigableString, Tag

from webmemory.memory.models import CodeBlock, DocumentImage, DocumentLink, DocumentSection
from webmemory.parser.html_cleaner import clean_html


@dataclass(frozen=True)
class SemanticDocument:
    markdown: str
    plain_text: str
    sections: list[DocumentSection] = field(default_factory=list)
    code_blocks: list[CodeBlock] = field(default_factory=list)
    links: list[DocumentLink] = field(default_factory=list)
    images: list[DocumentImage] = field(default_factory=list)


class HtmlDocumentParser:
    def parse(self, html: str, base_url: str = "") -> SemanticDocument:
        soup = BeautifulSoup(clean_html(html), "html.parser")
        root = soup.body or soup
        links: list[DocumentLink] = []
        images: list[DocumentImage] = []
        code_blocks: list[CodeBlock] = []

        markdown = self._blocks_to_markdown(root, base_url, links, images, code_blocks)
        markdown = self._normalize_markdown(markdown)
        plain_text = self._markdown_to_plain_text(markdown)
        sections = self._sections_from_markdown(markdown)
        return SemanticDocument(
            markdown=markdown,
            plain_text=plain_text,
            sections=sections,
            code_blocks=code_blocks,
            links=self._dedupe_links(links),
            images=self._dedupe_images(images),
        )

    def _blocks_to_markdown(
        self,
        node: Tag,
        base_url: str,
        links: list[DocumentLink],
        images: list[DocumentImage],
        code_blocks: list[CodeBlock],
    ) -> str:
        parts = []
        for child in node.children:
            rendered = self._render_block(child, base_url, links, images, code_blocks)
            if rendered:
                parts.append(rendered)
        return "\n\n".join(parts)

    def _render_block(
        self,
        node,
        base_url: str,
        links: list[DocumentLink],
        images: list[DocumentImage],
        code_blocks: list[CodeBlock],
    ) -> str:
        if isinstance(node, NavigableString):
            return node.strip()
        if not isinstance(node, Tag):
            return ""

        name = node.name.lower()
        if name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            level = int(name[1])
            text = self._inline_text(node, base_url, links, images)
            return f"{'#' * level} {text}" if text else ""
        if name == "p":
            return self._inline_text(node, base_url, links, images)
        if name == "br":
            return "\n"
        if name == "blockquote":
            text = self._blocks_to_markdown(node, base_url, links, images, code_blocks)
            return "\n".join(f"> {line}" if line else ">" for line in text.splitlines())
        if name == "pre":
            return self._render_code_block(node, code_blocks)
        if name in {"ul", "ol"}:
            return self._render_list(node, base_url, links, images, code_blocks, ordered=name == "ol")
        if name == "table":
            return self._render_table(node, base_url, links, images)
        if name == "img":
            return self._render_image(node, base_url, images)
        if name in {"article", "main", "section", "div", "body"}:
            return self._blocks_to_markdown(node, base_url, links, images, code_blocks)
        if name in {"hr"}:
            return "---"
        if name in {"figure"}:
            return self._blocks_to_markdown(node, base_url, links, images, code_blocks)
        if name in {"figcaption"}:
            text = self._inline_text(node, base_url, links, images)
            return f"*{text}*" if text else ""

        return self._inline_text(node, base_url, links, images)

    def _inline_text(
        self,
        node: Tag,
        base_url: str,
        links: list[DocumentLink],
        images: list[DocumentImage],
    ) -> str:
        parts = []
        for child in node.children:
            if isinstance(child, NavigableString):
                parts.append(str(child))
                continue
            if not isinstance(child, Tag):
                continue
            name = child.name.lower()
            if name == "a":
                text = self._collapse_whitespace(self._inline_text(child, base_url, links, images))
                href = child.get("href", "").strip()
                absolute = urljoin(base_url, href) if href else ""
                if text and absolute:
                    links.append(DocumentLink(text=text, url=absolute))
                    parts.append(f"[{self._escape_inline(text)}]({absolute})")
                else:
                    parts.append(text)
            elif name == "img":
                parts.append(self._render_image(child, base_url, images))
            elif name == "code":
                code = child.get_text("", strip=True)
                parts.append(f"`{code}`" if code else "")
            elif name in {"strong", "b"}:
                text = self._inline_text(child, base_url, links, images)
                parts.append(f"**{text}**" if text else "")
            elif name in {"em", "i"}:
                text = self._inline_text(child, base_url, links, images)
                parts.append(f"*{text}*" if text else "")
            elif name == "br":
                parts.append("\n")
            else:
                parts.append(self._inline_text(child, base_url, links, images))
        return self._collapse_whitespace("".join(parts))

    def _render_code_block(self, node: Tag, code_blocks: list[CodeBlock]) -> str:
        code_node = node.find("code") or node
        code = code_node.get_text("\n", strip=False).strip("\n")
        language = self._code_language(code_node) or self._code_language(node)
        code_blocks.append(CodeBlock(language=language, code=code))
        return f"```{language}\n{code}\n```"

    def _code_language(self, node: Tag) -> str:
        classes = node.get("class") or []
        for class_name in classes:
            match = re.match(r"(?:language|lang)-(.+)", class_name)
            if match:
                return match.group(1).strip()
        return ""

    def _render_list(
        self,
        node: Tag,
        base_url: str,
        links: list[DocumentLink],
        images: list[DocumentImage],
        code_blocks: list[CodeBlock],
        ordered: bool,
    ) -> str:
        lines = []
        index = 1
        for item in node.find_all("li", recursive=False):
            text = self._blocks_to_markdown(item, base_url, links, images, code_blocks)
            text = text or self._inline_text(item, base_url, links, images)
            prefix = f"{index}. " if ordered else "- "
            item_lines = text.splitlines() or [""]
            lines.append(prefix + item_lines[0])
            lines.extend(f"  {line}" for line in item_lines[1:] if line)
            index += 1
        return "\n".join(lines)

    def _render_table(
        self,
        node: Tag,
        base_url: str,
        links: list[DocumentLink],
        images: list[DocumentImage],
    ) -> str:
        rows = []
        for tr in node.find_all("tr"):
            cells = tr.find_all(["th", "td"])
            row = [self._escape_table_cell(self._inline_text(cell, base_url, links, images)) for cell in cells]
            if row:
                rows.append(row)
        if not rows:
            return ""

        width = max(len(row) for row in rows)
        normalized = [row + [""] * (width - len(row)) for row in rows]
        header = normalized[0]
        separator = ["---"] * width
        body = normalized[1:]
        table_lines = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join(separator) + " |",
        ]
        table_lines.extend("| " + " | ".join(row) + " |" for row in body)
        return "\n".join(table_lines)

    def _render_image(self, node: Tag, base_url: str, images: list[DocumentImage]) -> str:
        src = node.get("src", "").strip()
        if not src:
            return ""
        absolute = urljoin(base_url, src)
        alt = node.get("alt", "").strip()
        title = node.get("title", "").strip()
        images.append(DocumentImage(alt=alt, src=absolute, title=title))
        title_part = f' "{title}"' if title else ""
        return f"![{self._escape_inline(alt)}]({absolute}{title_part})"

    def _sections_from_markdown(self, markdown: str) -> list[DocumentSection]:
        sections: list[DocumentSection] = []
        current_level = 1
        current_title = "Document"
        current_lines: list[str] = []

        def flush() -> None:
            content = self._normalize_markdown("\n".join(current_lines))
            if content:
                sections.append(
                    DocumentSection(
                        level=current_level,
                        title=current_title,
                        markdown=content,
                        plain_text=self._markdown_to_plain_text(content),
                    )
                )

        for line in markdown.splitlines():
            match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if match:
                flush()
                current_level = len(match.group(1))
                current_title = match.group(2).strip()
                current_lines = [line]
            else:
                current_lines.append(line)
        flush()
        return sections

    def _markdown_to_plain_text(self, markdown: str) -> str:
        text = re.sub(r"```[\s\S]*?```", lambda m: m.group(0).strip("`"), markdown)
        text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"[*_`>|-]", " ", text)
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())

    def _normalize_markdown(self, markdown: str) -> str:
        markdown = re.sub(r"[ \t]+\n", "\n", markdown or "")
        markdown = re.sub(r"\n{3,}", "\n\n", markdown)
        return markdown.strip()

    def _collapse_whitespace(self, value: str) -> str:
        return re.sub(r"[ \t\r\f\v]+", " ", value or "").strip()

    def _escape_inline(self, value: str) -> str:
        return (value or "").replace("[", "\\[").replace("]", "\\]")

    def _escape_table_cell(self, value: str) -> str:
        return self._collapse_whitespace(value).replace("|", "\\|")

    def _dedupe_links(self, links: list[DocumentLink]) -> list[DocumentLink]:
        seen = set()
        out = []
        for link in links:
            key = (link.text, link.url)
            if key not in seen:
                seen.add(key)
                out.append(link)
        return out

    def _dedupe_images(self, images: list[DocumentImage]) -> list[DocumentImage]:
        seen = set()
        out = []
        for image in images:
            key = (image.alt, image.src, image.title)
            if key not in seen:
                seen.add(key)
                out.append(image)
        return out
