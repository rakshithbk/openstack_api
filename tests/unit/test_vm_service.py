from __future__ import annotations

import unittest

from openstack_vm_api.domain.exceptions import InvalidVmTransitionError, VmNotFoundError
from openstack_vm_api.domain.models import VmStatus
from openstack_vm_api.infrastructure.providers.fake_provider import InMemoryComputeProvider
from openstack_vm_api.services.vm_service import CreateVmCommand, VmService


class VmServiceTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.provider = InMemoryComputeProvider()
        self.service = VmService(self.provider)

    def test_create_vm_defaults_to_active(self) -> None:
        vm = self.service.create_vm(
            CreateVmCommand(
                name="vm-1",
                image_id="ubuntu-22.04",
                flavor_id="m1.small",
                network_ids=["private-net"],
                metadata={"owner": "candidate"},
            )
        )

        self.assertEqual(VmStatus.active, vm.status)
        self.assertEqual("candidate", vm.metadata["owner"])

    def test_stop_then_start_vm(self) -> None:
        vm = self.service.create_vm(
            CreateVmCommand(
                name="vm-2",
                image_id="ubuntu-22.04",
                flavor_id="m1.small",
                network_ids=["private-net"],
                metadata={},
            )
        )

        stopped = self.service.stop_vm(vm.id)
        restarted = self.service.start_vm(vm.id)

        self.assertEqual(VmStatus.stopped, stopped.status)
        self.assertEqual(VmStatus.active, restarted.status)

    def test_cannot_stop_missing_vm(self) -> None:
        with self.assertRaises(VmNotFoundError):
            self.service.stop_vm("missing")

    def test_cannot_stop_already_stopped_vm(self) -> None:
        vm = self.service.create_vm(
            CreateVmCommand(
                name="vm-3",
                image_id="ubuntu-22.04",
                flavor_id="m1.small",
                network_ids=["private-net"],
                metadata={},
            )
        )
        self.service.stop_vm(vm.id)

        with self.assertRaises(InvalidVmTransitionError):
            self.service.stop_vm(vm.id)


if __name__ == "__main__":
    unittest.main()

