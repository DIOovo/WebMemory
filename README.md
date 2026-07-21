# WebMemory

WebMemory is a local-first personal AI knowledge memory layer for saved web pages.

The MVP implements:

- FastAPI backend
- Page save API
- HTML to clean text extraction
- Markdown and JSON knowledge assets
- SQLite storage with FTS5 search

## Backend Setup

```bash
cd apps/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn webmemory.main:app --reload --host 127.0.0.1 --port 8765
```

## Save A Test Page

```bash
curl -X POST http://127.0.0.1:8765/api/save-page \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "title": "Example Domain",
    "html": "<html><head><title>Example Domain</title></head><body><main><h1>Example Domain</h1><p>This page is a test page about WebMemory and knowledge capture.</p></main></body></html>",
    "text": "Example Domain\nThis page is a test page about WebMemory and knowledge capture.",
    "created_at": "2026-07-21T00:00:00Z"
  }'
```

## Search

```bash
curl "http://127.0.0.1:8765/api/search?q=WebMemory"
```

## Optional LLM Enrichment

WebMemory works without an API key. When OpenAI-compatible settings are present,
the save pipeline adds LLM-generated concepts, learning points, and questions.

Create `/Users/gaoheyang/Desktop/sea/WebMemory/apps/backend/.env`:

```env
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL=gpt-4.1-mini
```

If the LLM call fails or returns invalid JSON, WebMemory falls back to rule-based
summary, tags, and keywords.

## Chrome Extension

Build the extension:

```bash
cd apps/extension
npm install
npm run build
```

Load it in Chrome:

1. Open `chrome://extensions`.
2. Enable Developer mode.
3. Click "Load unpacked".
4. Select `/Users/gaoheyang/Desktop/sea/WebMemory/apps/extension/dist`.

Use it:

1. Start the backend on `http://127.0.0.1:8765`.
2. Open any normal web page, for example `https://example.com`.
3. Click the floating `🧠` button in the bottom-right corner.
4. Check `data/markdown`, `data/json`, and `data/webmemory.db`.
