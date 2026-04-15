from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from openstack_vm_api.api.dependencies import get_settings
from openstack_vm_api.api.routes import router
from openstack_vm_api.api.schemas import ErrorResponse
from openstack_vm_api.domain.exceptions import (
    InvalidVmTransitionError,
    ProviderConfigurationError,
    VmError,
    VmNotFoundError,
)


def app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="REST API for OpenStack VM lifecycle operations.",
    )
    application.include_router(router, prefix=settings.api_prefix)

    @application.exception_handler(VmNotFoundError)
    async def handle_not_found(_: Request, exc: VmNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content=ErrorResponse(detail=str(exc)).model_dump())

    @application.exception_handler(InvalidVmTransitionError)
    async def handle_conflict(_: Request, exc: InvalidVmTransitionError) -> JSONResponse:
        return JSONResponse(status_code=409, content=ErrorResponse(detail=str(exc)).model_dump())

    @application.exception_handler(ProviderConfigurationError)
    async def handle_provider_error(_: Request, exc: ProviderConfigurationError) -> JSONResponse:
        return JSONResponse(status_code=500, content=ErrorResponse(detail=str(exc)).model_dump())

    @application.exception_handler(VmError)
    async def handle_vm_error(_: Request, exc: VmError) -> JSONResponse:
        return JSONResponse(status_code=400, content=ErrorResponse(detail=str(exc)).model_dump())

    return application

