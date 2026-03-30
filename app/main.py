from __future__ import annotations

from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api import router
from app.db import init_db
from app.ratelimit import limiter


def create_app() -> FastAPI:
    app = FastAPI(title="Job Tracker API", version="1.0.0")
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

    @app.on_event("startup")
    def _startup():
        init_db()

    app.include_router(router)
    return app


app = create_app()

