from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.services.mqtt_ingestion_service import MQTTIngestionService


@asynccontextmanager
async def lifespan(app: FastAPI):
    mqtt_ingestion_service = MQTTIngestionService()
    app.state.mqtt_ingestion_service = mqtt_ingestion_service
    mqtt_ingestion_service.start()
    try:
        yield
    finally:
        mqtt_ingestion_service.stop()


def create_application() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/", tags=["Root"])
    def root() -> dict[str, str]:
        return {
            "message": f"{settings.app_name} is running",
            "docs": "/docs",
        }

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_application()
