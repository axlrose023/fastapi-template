import asyncio
import contextlib
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from prometheus_fastapi_instrumentator import PrometheusFastApiInstrumentator
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from . import SUMMARY
from .api.routes.users import users_router
from .config.config import ConfigDTO, create_application_config
from .database.session import setup_database
from .dependencies.stub import (
    AppConfigStub,
    DatabaseRepositoryStub,
    DatabaseStub,
    InjectContextManager,
    InjectStatic,
    SessionStub,
)
from .repository.database.base import DatabaseRepository
from .services.logging.logging_config import setup_structlog

logger = structlog.get_logger()


def create_app(
    configure_logging: bool = True,
    application_config: ConfigDTO | None = None,
) -> FastAPI:
    if not application_config:
        application_config = create_application_config()

    if configure_logging:
        setup_structlog(
            mode=application_config.logging.mode,
            level=application_config.logging.level,
        )

    database = setup_database(config=application_config)
    database_repository = DatabaseRepository.create(
        session_maker=database.async_session_maker
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            pass

    application = FastAPI(
        title="FastAPI Template",
        version="1.0.0",
        summary=SUMMARY,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
        middleware=[
            Middleware(
                CORSMiddleware,
                allow_origins=["*"],
                allow_credentials=True,
                allow_methods=["*"],
                allow_headers=["*"],
            ),
        ],
    )

    # Setup dependency injection
    application.dependency_overrides[AppConfigStub] = InjectStatic(application_config)
    application.dependency_overrides[SessionStub] = InjectContextManager(
        database.async_session_maker
    )
    application.dependency_overrides[DatabaseStub] = InjectStatic(database)
    application.dependency_overrides[DatabaseRepositoryStub] = InjectStatic(
        database_repository
    )

    # Include routers
    application.include_router(users_router)

    # Setup Prometheus metrics
    PrometheusFastApiInstrumentator(should_group_status_codes=False).instrument(
        application
    ).expose(application, endpoint="/metrics")

    return application


app = create_app()
