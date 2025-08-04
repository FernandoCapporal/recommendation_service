import sys
import pytz
import logging
import uvicorn
from fastapi import FastAPI
from datetime import datetime
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

from recommendation_app.application.settings import Settings

settings = Settings()
logger = logging.getLogger(settings.APPLICATION_ID)

app = FastAPI(
    title="recommendation_app",
    description="API for NLP in planea app",
    version=settings.VERSION,
    openapi_tags=[
        {
            "name": "Health Check",
            "description": "Health check endpoints"
        }
    ]
)

local_tz = pytz.timezone(settings.TIMEZONE)
startup_time = datetime.now(tz=local_tz)
logger.info(f"Service {settings.APPLICATION_ID} started at {startup_time.isoformat()}")


# Setup OpenTelemetry tracing
def setup_tracing():
    resource = Resource.create(attributes={
        "service.name": settings.APPLICATION_ID,
    })

    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)

    # Export to console for debugging purposes
    console_exporter = ConsoleSpanExporter()
    span_processor = BatchSpanProcessor(console_exporter)
    provider.add_span_processor(span_processor)


setup_tracing()
FastAPIInstrumentor.instrument_app(app)


# Logger configuration that aligns with Gunicorn's logging
def setup_logging():
    gunicorn_logger = logging.getLogger("gunicorn.error")

    if gunicorn_logger.handlers:
        logger.handlers = gunicorn_logger.handlers
        logger.setLevel(gunicorn_logger.level)
    else:
        # Logging for local development
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(levelname)s %(asctime)s [%(name)s] %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)


setup_logging()


@app.get(f"{settings.BASE_PATH}/health_check", tags=["Health Check"])
async def health_check():
    return {
        "app": f'{settings.APPLICATION_ID}:{settings.VERSION}',
        "status": "Up and running",
        "started_at": startup_time.isoformat(),
        "timezone": settings.TIMEZONE,
    }


# Useful for add new routers from other files
# app.include_router(endpoints.router, prefix=f"{settings.BASE_PATH}", tags=["Events"])

if __name__ == "__main__":
    logger.info("Starting server with Uvicorn")
    uvicorn.run(app, host='0.0.0.0', port=8081, loop='asyncio')
