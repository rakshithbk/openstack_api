from __future__ import annotations

from datetime import UTC, datetime
from importlib import import_module
from typing import Any

from openstack_vm_api.core.config import Settings
from openstack_vm_api.domain.exceptions import ProviderConfigurationError, VmNotFoundError
from openstack_vm_api.domain.models import NetworkAttachment, VirtualMachine, VmStatus


class OpenStackSDKComputeProvider:
    """Thin adapter around openstacksdk for future production integration."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._conn = self._build_connection()

    def list_vms(self) -> list[VirtualMachine]:
        return [self._to_domain(server) for server in self._conn.compute.servers(details=True)]

    def create_vm(
        self,
        *,
        name: str,
        image_id: str,
        flavor_id: str,
        network_ids: list[str],
        metadata: dict[str, str],
    ) -> VirtualMachine:
        server = self._conn.compute.create_server(
            name=name,
            image_id=image_id,
            flavor_id=flavor_id,
            networks=[{"uuid": network_id} for network_id in network_ids],
            metadata=metadata,
        )
        server = self._conn.compute.wait_for_server(server)
        return self._to_domain(server)

    def get_vm(self, vm_id: str) -> VirtualMachine:
        server = self._conn.compute.find_server(vm_id)
        if server is None:
            raise VmNotFoundError(f"VM '{vm_id}' was not found.")
        return self._to_domain(server)

    def start_vm(self, vm_id: str) -> VirtualMachine:
        server = self._require_server(vm_id)
        self._conn.compute.start_server(server)
        return self.get_vm(vm_id)

    def stop_vm(self, vm_id: str) -> VirtualMachine:
        server = self._require_server(vm_id)
        self._conn.compute.stop_server(server)
        return self.get_vm(vm_id)

    def reboot_vm(self, vm_id: str) -> VirtualMachine:
        server = self._require_server(vm_id)
        self._conn.compute.reboot_server(server, reboot_type="SOFT")
        return self.get_vm(vm_id)

    def delete_vm(self, vm_id: str) -> None:
        server = self._require_server(vm_id)
        self._conn.compute.delete_server(server, ignore_missing=False)

    def _build_connection(self) -> Any:
        if not self._settings.openstack_cloud:
            raise ProviderConfigurationError(
                "OPENSTACK_CLOUD must be set when PROVIDER_BACKEND=openstack."
            )
        try:
            connection_module = import_module("openstack.connection")
        except ImportError as exc:
            raise ProviderConfigurationError(
                "Install the optional dependency group 'openstack' to use the OpenStack provider."
            ) from exc

        return connection_module.from_config(
            cloud=self._settings.openstack_cloud,
            region_name=self._settings.openstack_region_name,
            interface=self._settings.openstack_interface,
        )

    def _require_server(self, vm_id: str) -> Any:
        server = self._conn.compute.find_server(vm_id)
        if server is None:
            raise VmNotFoundError(f"VM '{vm_id}' was not found.")
        return server

    def _to_domain(self, server: Any) -> VirtualMachine:
        network_ids = []
        addresses = getattr(server, "addresses", {}) or {}
        for key in addresses.keys():
            network_ids.append(str(key))
        status = self._map_status(getattr(server, "status", "ERROR"))
        return VirtualMachine(
            id=str(server.id),
            name=str(server.name),
            image_id=str(getattr(server, "image", {}).get("id", "")),
            flavor_id=str(getattr(server, "flavor", {}).get("id", "")),
            networks=[NetworkAttachment(network_id=network_id) for network_id in network_ids],
            metadata=getattr(server, "metadata", {}) or {},
            status=status,
            created_at=self._parse_datetime(server.created_at),
            updated_at=self._parse_datetime(server.updated_at),
        )

    @staticmethod
    def _map_status(raw_status: str) -> VmStatus:
        normalized = raw_status.upper()
        if normalized == "ACTIVE":
            return VmStatus.active
        if normalized in {"SHUTOFF", "STOPPED"}:
            return VmStatus.stopped
        if normalized == "REBOOT":
            return VmStatus.rebooting
        if normalized == "BUILD":
            return VmStatus.building
        if normalized == "DELETED":
            return VmStatus.deleted
        return VmStatus.error

    @staticmethod
    def _parse_datetime(value: datetime | str | None) -> datetime:
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            normalized = value.replace("Z", "+00:00")
            parsed = datetime.fromisoformat(normalized)
            if parsed.tzinfo is None:
                return parsed.replace(tzinfo=UTC)
            return parsed
        return datetime.now(UTC)
