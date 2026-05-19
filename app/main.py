import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.api.v1.documents import router as documents_router

settings = get_settings()
logger = logging.getLogger("uvicorn.error")


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, debug=settings.debug)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    async def startup() -> None:
        # Initialize async DB engine + sessionmaker and attach to app.state
        engine = create_async_engine(
            settings.async_database_url, future=True, echo=settings.debug
        )
        app.state.engine = engine
        app.state.sessionmaker = async_sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False
        )
        logger.info("Async engine and sessionmaker initialized")

        # NOTE: Vector DB and Neo4j clients could be initialized here and attached
        # to app.state for reuse across requests.

    @app.on_event("shutdown")
    async def shutdown() -> None:
        await app.state.engine.dispose()
        logger.info("Async engine disposed")

    app.include_router(documents_router, prefix="/api/v1/documents", tags=["documents"])
    return app


app = create_app()
