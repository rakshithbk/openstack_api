from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "OpenStack VM Lifecycle API"
    app_env: str = "local"
    api_prefix: str = "/api/v1"
    provider_backend: str = "memory"
    openstack_cloud: str | None = None
    openstack_region_name: str | None = None
    openstack_interface: str = "public"


def load_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "OpenStack VM Lifecycle API"),
        app_env=os.getenv("APP_ENV", "local"),
        api_prefix=os.getenv("API_PREFIX", "/api/v1"),
        provider_backend=os.getenv("PROVIDER_BACKEND", "memory"),
        openstack_cloud=os.getenv("OPENSTACK_CLOUD") or None,
        openstack_region_name=os.getenv("OPENSTACK_REGION_NAME") or None,
        openstack_interface=os.getenv("OPENSTACK_INTERFACE", "public"),
    )

