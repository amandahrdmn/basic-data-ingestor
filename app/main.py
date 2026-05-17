from fastapi import FastAPI

from app.api.routes import router as api_router
from app.errors.error_handlers import register_error_handlers
from app.settings import APP_NAME, DEBUG


def create_app() -> FastAPI:
    app = FastAPI(title=APP_NAME, debug=DEBUG)

    register_error_handlers(app)

    app.include_router(api_router)

    return app


app = create_app()
