from __future__ import annotations

from typing import Protocol

from openstack_vm_api.domain.models import VirtualMachine


class ComputeProvider(Protocol):
    def list_vms(self) -> list[VirtualMachine]:
        ...

    def create_vm(
        self,
        *,
        name: str,
        image_id: str,
        flavor_id: str,
        network_ids: list[str],
        metadata: dict[str, str],
    ) -> VirtualMachine:
        ...

    def get_vm(self, vm_id: str) -> VirtualMachine:
        ...

    def start_vm(self, vm_id: str) -> VirtualMachine:
        ...

    def stop_vm(self, vm_id: str) -> VirtualMachine:
        ...

    def reboot_vm(self, vm_id: str) -> VirtualMachine:
        ...

    def delete_vm(self, vm_id: str) -> None:
        ...

