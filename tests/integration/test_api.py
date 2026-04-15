from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from openstack_vm_api.api.dependencies import get_provider, get_settings
from openstack_vm_api.app import app


class ApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        get_provider.cache_clear()
        get_settings.cache_clear()
        self.client = TestClient(app())

    def tearDown(self) -> None:
        get_provider.cache_clear()
        get_settings.cache_clear()

    def test_healthcheck(self) -> None:
        response = self.client.get("/api/v1/healthz")

        self.assertEqual(200, response.status_code)
        self.assertEqual("ok", response.json()["status"])

    def test_full_vm_lifecycle(self) -> None:
        create_response = self.client.post(
            "/api/v1/vms",
            json={
                "name": "api-vm",
                "image_id": "ubuntu-22.04",
                "flavor_id": "m1.small",
                "network_ids": ["private-net"],
                "metadata": {"team": "platform"},
            },
        )
        self.assertEqual(201, create_response.status_code)
        created = create_response.json()
        vm_id = created["id"]
        self.assertEqual("ACTIVE", created["status"])

        stop_response = self.client.post(f"/api/v1/vms/{vm_id}/actions", json={"action": "stop"})
        self.assertEqual(200, stop_response.status_code)
        self.assertEqual("STOPPED", stop_response.json()["status"])

        start_response = self.client.post(f"/api/v1/vms/{vm_id}/actions", json={"action": "start"})
        self.assertEqual(200, start_response.status_code)
        self.assertEqual("ACTIVE", start_response.json()["status"])

        delete_response = self.client.delete(f"/api/v1/vms/{vm_id}")
        self.assertEqual(204, delete_response.status_code)

        fetch_response = self.client.get(f"/api/v1/vms/{vm_id}")
        self.assertEqual(404, fetch_response.status_code)


if __name__ == "__main__":
    unittest.main()

