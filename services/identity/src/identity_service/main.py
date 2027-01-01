import logging

from fastapi import FastAPI

from identity_service.config import Settings

logger = logging.getLogger(__name__)


def configure_logging(level: str) -> None:
    # The root logger keeps its WARNING level, so DEBUG shows our messages
    # without the internal messages of every library.
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("identity_service").setLevel(level)


def create_app() -> FastAPI:
    settings = Settings()
    configure_logging(settings.log_level)

    app = FastAPI(title="SmartCart Identity Service")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    logger.info("Identity Service created with log level %s", settings.log_level)
    return app
