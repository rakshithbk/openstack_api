from __future__ import annotations

from copy import deepcopy
from threading import Lock

from openstack_vm_api.domain.exceptions import InvalidVmTransitionError, VmNotFoundError
from openstack_vm_api.domain.models import NetworkAttachment, VirtualMachine, VmStatus


class InMemoryComputeProvider:
    """A deterministic provider used for the proof-of-concept and tests."""

    def __init__(self) -> None:
        self._items: dict[str, VirtualMachine] = {}
        self._lock = Lock()

    def list_vms(self) -> list[VirtualMachine]:
        with self._lock:
            return [self._clone(vm) for vm in self._items.values()]

    def create_vm(
        self,
        *,
        name: str,
        image_id: str,
        flavor_id: str,
        network_ids: list[str],
        metadata: dict[str, str],
    ) -> VirtualMachine:
        vm = VirtualMachine(
            name=name,
            image_id=image_id,
            flavor_id=flavor_id,
            networks=[NetworkAttachment(network_id=network_id) for network_id in network_ids],
            metadata=metadata,
            status=VmStatus.active,
        )
        with self._lock:
            self._items[vm.id] = vm
        return self._clone(vm)

    def get_vm(self, vm_id: str) -> VirtualMachine:
        with self._lock:
            vm = self._items.get(vm_id)
            if vm is None:
                raise VmNotFoundError(f"VM '{vm_id}' was not found.")
            return self._clone(vm)

    def start_vm(self, vm_id: str) -> VirtualMachine:
        with self._lock:
            vm = self._require_vm(vm_id)
            if vm.status == VmStatus.active:
                raise InvalidVmTransitionError("VM is already running.")
            if vm.status in {VmStatus.deleting, VmStatus.deleted}:
                raise InvalidVmTransitionError("Deleted VMs cannot be started.")
            vm.status = VmStatus.active
            vm.touch()
            return self._clone(vm)

    def stop_vm(self, vm_id: str) -> VirtualMachine:
        with self._lock:
            vm = self._require_vm(vm_id)
            if vm.status == VmStatus.stopped:
                raise InvalidVmTransitionError("VM is already stopped.")
            if vm.status in {VmStatus.deleting, VmStatus.deleted}:
                raise InvalidVmTransitionError("Deleted VMs cannot be stopped.")
            vm.status = VmStatus.stopped
            vm.touch()
            return self._clone(vm)

    def reboot_vm(self, vm_id: str) -> VirtualMachine:
        with self._lock:
            vm = self._require_vm(vm_id)
            if vm.status in {VmStatus.deleting, VmStatus.deleted}:
                raise InvalidVmTransitionError("Deleted VMs cannot be rebooted.")
            vm.status = VmStatus.rebooting
            vm.touch()
            vm.status = VmStatus.active
            vm.touch()
            return self._clone(vm)

    def delete_vm(self, vm_id: str) -> None:
        with self._lock:
            vm = self._require_vm(vm_id)
            vm.status = VmStatus.deleting
            vm.touch()
            vm.status = VmStatus.deleted
            vm.touch()
            del self._items[vm_id]

    def _require_vm(self, vm_id: str) -> VirtualMachine:
        vm = self._items.get(vm_id)
        if vm is None:
            raise VmNotFoundError(f"VM '{vm_id}' was not found.")
        return vm

    @staticmethod
    def _clone(vm: VirtualMachine) -> VirtualMachine:
        return deepcopy(vm)
