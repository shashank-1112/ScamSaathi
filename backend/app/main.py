import hmac
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from . import models  # noqa: F401  registers tables
from .api import dashboard
from .config import get_settings
from .db import Base, engine, get_db
from .services import cleanup
from .whatsapp import webhook

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
WEB_DIST = Path(__file__).resolve().parents[2] / "web" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    s.validate_for_prod()
    # MVP: create tables on start. Move to Alembic migrations before the first schema change in production.
    Base.metadata.create_all(engine)
    logging.getLogger("scamsaathi").info(
        "Starting env=%s whatsapp=%s ai=%s", s.env, s.wa_enabled, bool(s.gemini_api_key)
    )
    yield


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(title="ScamSaathi", lifespan=lifespan, docs_url="/docs" if s.is_dev else None, redoc_url=None)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        resp = await call_next(request)
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "no-referrer")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        if not s.is_dev:
            resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
        return resp

    @app.get("/healthz")
    def healthz():
        return {"ok": True}

    @app.post("/internal/cleanup")
    def internal_cleanup(x_internal_token: str = Header(default=""), db: Session = Depends(get_db)):
        if not hmac.compare_digest(x_internal_token, s.internal_token):
            raise HTTPException(403)
        return cleanup(db)

    app.include_router(webhook.router)
    app.include_router(dashboard.router)
    if s.is_dev:
        from .api import dev

        app.include_router(dev.router)

    @app.exception_handler(404)
    async def not_found(request: Request, exc):
        # Unknown /api paths stay JSON; everything else falls back to the dashboard app.
        if request.url.path.startswith(("/api", "/webhooks", "/internal")) or not (WEB_DIST / "index.html").exists():
            detail = getattr(exc, "detail", "Not found")
            return JSONResponse({"detail": detail}, status_code=404)
        return FileResponse(WEB_DIST / "index.html")

    if WEB_DIST.exists():
        app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
    return app


app = create_app()
