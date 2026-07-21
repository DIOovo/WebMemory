import type { PageMetadata, PagePayload } from "../types/page";

function readMetaContent(name: string): string | undefined {
  const selectors = [
    `meta[name="${name}"]`,
    `meta[property="${name}"]`,
    `meta[property="og:${name}"]`
  ];
  for (const selector of selectors) {
    const node = document.querySelector<HTMLMetaElement>(selector);
    const content = node?.content?.trim();
    if (content) {
      return content;
    }
  }
  return undefined;
}

function captureMetadata(): PageMetadata {
  const canonical = document.querySelector<HTMLLinkElement>('link[rel~="canonical"]');
  return {
    canonical_url: canonical?.href,
    description: readMetaContent("description"),
    keywords: readMetaContent("keywords")
  };
}

export function capturePage(): PagePayload {
  return {
    url: window.location.href,
    title: document.title || window.location.href,
    html: document.documentElement.outerHTML,
    text: document.body?.innerText || "",
    created_at: new Date().toISOString(),
    metadata: captureMetadata()
  };
}
