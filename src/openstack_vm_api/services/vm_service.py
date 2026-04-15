from __future__ import annotations

from dataclasses import dataclass

from openstack_vm_api.domain.models import VirtualMachine
from openstack_vm_api.ports.compute import ComputeProvider


@dataclass(slots=True)
class CreateVmCommand:
    name: str
    image_id: str
    flavor_id: str
    network_ids: list[str]
    metadata: dict[str, str]


class VmService:
    def __init__(self, provider: ComputeProvider) -> None:
        self._provider = provider

    def list_vms(self) -> list[VirtualMachine]:
        return self._provider.list_vms()

    def create_vm(self, command: CreateVmCommand) -> VirtualMachine:
        return self._provider.create_vm(
            name=command.name,
            image_id=command.image_id,
            flavor_id=command.flavor_id,
            network_ids=command.network_ids,
            metadata=command.metadata,
        )

    def get_vm(self, vm_id: str) -> VirtualMachine:
        return self._provider.get_vm(vm_id)

    def start_vm(self, vm_id: str) -> VirtualMachine:
        return self._provider.start_vm(vm_id)

    def stop_vm(self, vm_id: str) -> VirtualMachine:
        return self._provider.stop_vm(vm_id)

    def reboot_vm(self, vm_id: str) -> VirtualMachine:
        return self._provider.reboot_vm(vm_id)

    def delete_vm(self, vm_id: str) -> None:
        self._provider.delete_vm(vm_id)

