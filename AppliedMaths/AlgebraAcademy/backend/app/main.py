"""Application factory."""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from starlette.responses import Response

from . import db as dbm
from .config import Settings
from .errors import install_error_handlers
from .routers import assess, auth, content, insights, learning_tracks, materials
from .services import ai, content_builder

log = logging.getLogger("algebra_academy")


def create_app(settings: Settings | None = None, ai_provider=None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="Algebra Academy", version="1.0.0", docs_url="/api/docs", openapi_url="/api/openapi.json")
    app.state.settings = settings
    app.state.ai_provider = ai_provider or ai.get_provider(settings)

    boot = dbm.connect(settings.database_path)
    applied = dbm.migrate(boot)
    reset = content_builder.reset_non_ai_practice_lessons(boot)
    boot.close()
    if reset:
        log.info("Removed %d template/bank exercises from practice lessons; the AI writes them when the lesson is opened", reset)
    if applied:
        log.info("Applied migrations: %s", ", ".join(applied))

    install_error_handlers(app)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                       allow_methods=["*"], allow_headers=["*"])

    @app.middleware("http")
    async def unit_of_work(request: Request, call_next):
        """One SQLite connection per request, committed before the response is returned and rolled back on any error."""
        conn: sqlite3.Connection = dbm.connect(settings.database_path)
        request.state.db = conn
        try:
            response: Response = await call_next(request)
            if response.status_code < 400:
                conn.commit()
            else:
                conn.rollback()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault("X-Frame-Options", "DENY")
        return response

    for r in (auth.router, content.router, assess.router, insights.router, materials.router, learning_tracks.router):
        app.include_router(r)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    dist = Path(settings.frontend_dist)
    if dist.joinpath("index.html").exists():
        index = dist / "index.html"

        @app.get("/{path:path}", include_in_schema=False)
        def spa(path: str):
            if path.startswith("api/"):
                return JSONResponse({"error": {"code": "not_found", "message": "Unknown API endpoint", "details": None}}, status_code=404)
            candidate = (dist / path).resolve()
            if path and candidate.is_file() and dist.resolve() in candidate.parents:
                return FileResponse(candidate)
            return FileResponse(index)
    return app


def app_factory() -> FastAPI:  # for `uvicorn app.main:app_factory --factory`
    return create_app()
