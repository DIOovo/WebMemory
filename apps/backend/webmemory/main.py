from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from webmemory.api.routes import router
from webmemory.storage.sqlite import SQLiteStorage

WEB_DIR = Path(__file__).resolve().parent / "web"


def create_app() -> FastAPI:
    app = FastAPI(
        title="WebMemory",
        version="0.1.0",
        description="Local-first page memory backend for personal AI knowledge capture.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def startup() -> None:
        SQLiteStorage().init_db()

    app.include_router(router, prefix="/api")
    app.mount("/web/static", StaticFiles(directory=WEB_DIR / "static"), name="web-static")

    @app.get("/memory", response_class=HTMLResponse)
    def memory_browser() -> HTMLResponse:
        return HTMLResponse((WEB_DIR / "memory.html").read_text(encoding="utf-8"))

    @app.get("/sites", response_class=HTMLResponse)
    def sites_browser() -> HTMLResponse:
        return HTMLResponse((WEB_DIR / "sites.html").read_text(encoding="utf-8"))

    return app


app = create_app()
