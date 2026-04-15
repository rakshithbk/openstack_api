from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from openstack_vm_api.domain.models import VmAction, VmStatus


class NetworkAttachmentResponse(BaseModel):
    network_id: str


class CreateVmRequest(BaseModel):
    name: str = Field(..., examples=["candidate-api-vm"])
    image_id: str = Field(..., examples=["ubuntu-22.04"])
    flavor_id: str = Field(..., examples=["m1.small"])
    network_ids: list[str] = Field(..., min_length=1, examples=[["private-net"]])
    metadata: dict[str, str] = Field(default_factory=dict)


class VmActionRequest(BaseModel):
    action: VmAction


class VmResponse(BaseModel):
    id: str
    name: str
    image_id: str
    flavor_id: str
    status: VmStatus
    networks: list[NetworkAttachmentResponse]
    metadata: dict[str, str]
    created_at: datetime
    updated_at: datetime


class VmListResponse(BaseModel):
    items: list[VmResponse]


class HealthResponse(BaseModel):
    status: str
    environment: str
    provider_backend: str


class ErrorResponse(BaseModel):
    detail: str

