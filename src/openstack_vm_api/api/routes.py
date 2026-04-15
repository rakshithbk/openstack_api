from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from openstack_vm_api.api.dependencies import get_settings, get_vm_service
from openstack_vm_api.api.schemas import (
    CreateVmRequest,
    ErrorResponse,
    HealthResponse,
    VmActionRequest,
    VmListResponse,
    VmResponse,
)
from openstack_vm_api.core.config import Settings
from openstack_vm_api.domain.models import VirtualMachine
from openstack_vm_api.services.vm_service import CreateVmCommand, VmService

router = APIRouter()
SettingsDependency = Annotated[Settings, Depends(get_settings)]
VmServiceDependency = Annotated[VmService, Depends(get_vm_service)]


def _to_response(vm: VirtualMachine) -> VmResponse:
    return VmResponse.model_validate(vm, from_attributes=True)


@router.get("/healthz", response_model=HealthResponse, tags=["platform"])
def healthcheck(settings: SettingsDependency) -> HealthResponse:
    return HealthResponse(
        status="ok",
        environment=settings.app_env,
        provider_backend=settings.provider_backend,
    )


@router.get(
    "/vms",
    response_model=VmListResponse,
    responses={500: {"model": ErrorResponse}},
    tags=["vms"],
)
def list_vms(service: VmServiceDependency) -> VmListResponse:
    return VmListResponse(items=[_to_response(vm) for vm in service.list_vms()])


@router.post(
    "/vms",
    response_model=VmResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["vms"],
)
def create_vm(payload: CreateVmRequest, service: VmServiceDependency) -> VmResponse:
    command = CreateVmCommand(
        name=payload.name,
        image_id=payload.image_id,
        flavor_id=payload.flavor_id,
        network_ids=payload.network_ids,
        metadata=payload.metadata,
    )
    return _to_response(service.create_vm(command))


@router.get(
    "/vms/{vm_id}",
    response_model=VmResponse,
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["vms"],
)
def get_vm(vm_id: str, service: VmServiceDependency) -> VmResponse:
    return _to_response(service.get_vm(vm_id))


@router.post(
    "/vms/{vm_id}/actions",
    response_model=VmResponse,
    responses={
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    tags=["vms"],
)
def run_vm_action(
    vm_id: str,
    payload: VmActionRequest,
    service: VmServiceDependency,
) -> VmResponse:
    if payload.action.value == "start":
        return _to_response(service.start_vm(vm_id))
    if payload.action.value == "stop":
        return _to_response(service.stop_vm(vm_id))
    return _to_response(service.reboot_vm(vm_id))


@router.delete(
    "/vms/{vm_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["vms"],
)
def delete_vm(vm_id: str, service: VmServiceDependency) -> Response:
    service.delete_vm(vm_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
