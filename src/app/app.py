from src.postgres.seed_db import SeedDB
from src.app.routers import routers
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import time

from src.utils.console_logger import log_info, log_error


def create_app() -> FastAPI:
    app = FastAPI(
        title="Query Craft Agent",
        version="1.0.0",
        docs_url="/doc",
        dependencies=[],
        middleware=[],
    )

    # Add CORS middleware
    # Makes API accessible from any frontend.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allows all origins
        allow_credentials=True,
        allow_methods=["*"],  # Allows all methods
        allow_headers=["*"],  # Allows all headers
    )

    # A logging middleware function for all HTTP requests
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        method = request.method
        path = request.url.path
        try:
            response = await call_next(request)
            duration_ms = int((time.time() - start_time) * 1000)
            log_info(
                "request completed",
                extra={
                    "method": method,
                    "path": path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
            return response
        except Exception as exc:
            duration_ms = int((time.time() - start_time) * 1000)
            log_error(
                "request failed",
                extra={
                    "method": method,
                    "path": path,
                    "error": str(exc),
                    "duration_ms": duration_ms,
                },
            )
            raise

    app.include_router(router=routers)

    @app.on_event("startup")
    async def init_db():
        log_info("App starting up...")
        seeder = SeedDB()
        try:
            await seeder.setup()  # <-- create tables + seed if needed
            log_info("Database initialized and seeded!")
        except Exception as exc:
            log_error("Database initialization failed!", extra={"error": str(exc)})
            raise

    return app


app = create_app()
