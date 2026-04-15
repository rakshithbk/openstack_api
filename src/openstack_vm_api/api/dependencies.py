from __future__ import annotations

from functools import lru_cache

from openstack_vm_api.core.config import Settings, load_settings
from openstack_vm_api.domain.exceptions import ProviderConfigurationError
from openstack_vm_api.infrastructure.providers.fake_provider import InMemoryComputeProvider
from openstack_vm_api.infrastructure.providers.openstack_sdk import OpenStackSDKComputeProvider
from openstack_vm_api.ports.compute import ComputeProvider
from openstack_vm_api.services.vm_service import VmService


@lru_cache
def get_settings() -> Settings:
    return load_settings()


@lru_cache
def get_provider() -> ComputeProvider:
    settings = get_settings()
    backend = settings.provider_backend.lower()
    if backend == "memory":
        return InMemoryComputeProvider()
    if backend == "openstack":
        return OpenStackSDKComputeProvider(settings)
    raise ProviderConfigurationError(f"Unsupported PROVIDER_BACKEND '{settings.provider_backend}'.")


def get_vm_service() -> VmService:
    return VmService(provider=get_provider())

