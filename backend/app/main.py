from importlib import import_module
from pkgutil import iter_modules

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings


def include_application_routers(app: FastAPI) -> None:
    """Include every router exposed by modules inside app.routes."""

    routes_package_name = f"{__package__}.routes"
    routes_package = import_module(routes_package_name)

    for module_info in iter_modules(routes_package.__path__):
        module = import_module(f"{routes_package_name}.{module_info.name}")
        router = getattr(module, "router", None)

        if isinstance(router, APIRouter):
            app.include_router(router, prefix=settings.api_v1_prefix)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    application = FastAPI(  
        title=settings.app_name,
        version=settings.app_version,
        description=settings.app_description,
        debug=settings.debug,
    )

    if settings.cors_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    include_application_routers(application)

    return application


app = create_app()
