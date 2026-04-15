#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000/api/v1}"

echo "Health:"
curl -s "${BASE_URL}/healthz" | jq .

echo
echo "Create VM:"
VM_ID="$(
  curl -s -X POST "${BASE_URL}/vms" \
    -H "Content-Type: application/json" \
    -d '{
      "name": "candidate-vm",
      "image_id": "ubuntu-22.04",
      "flavor_id": "m1.small",
      "network_ids": ["private-net"],
      "metadata": {"owner": "candidate"}
    }' | jq -r .id
)"
echo "Created: ${VM_ID}"

echo
echo "Stop VM:"
curl -s -X POST "${BASE_URL}/vms/${VM_ID}/actions" \
  -H "Content-Type: application/json" \
  -d '{"action": "stop"}' | jq .

echo
echo "Start VM:"
curl -s -X POST "${BASE_URL}/vms/${VM_ID}/actions" \
  -H "Content-Type: application/json" \
  -d '{"action": "start"}' | jq .

echo
echo "Delete VM:"
curl -s -o /dev/null -w "%{http_code}\n" -X DELETE "${BASE_URL}/vms/${VM_ID}"

