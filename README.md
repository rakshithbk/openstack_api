# OpenStack VM Lifecycle API

Proof-of-concept REST API for managing OpenStack virtual machine lifecycle operations. The repository is designed to show API design, Python engineering quality, and platform-minded delivery habits for the assessment prompt.

## What This Includes

- FastAPI-based REST service
- VM lifecycle endpoints for create, list, fetch, start, stop, reboot, and delete
- In-memory provider for a runnable local demo
- OpenStack SDK adapter seam for real backend integration
- Unit and integration tests
- Dockerfile, Makefile, and environment-based configuration
- Architecture writeup and roadmap/backlog

## Solution Summary

The service uses a layered design so the HTTP API does not depend directly on OpenStack SDK calls. A `ComputeProvider` contract sits between the application logic and infrastructure. For the working prototype, the API uses an in-memory implementation that behaves like a tiny compute control plane. For future production use, the repository includes an `OpenStackSDKComputeProvider` adapter that can be enabled by configuration.

This approach keeps the demo runnable in isolation while making the design choices explicit and extensible.

## Repository Structure

```text
.
├── docs/
├── scripts/
├── src/openstack_vm_api/
│   ├── api/
│   ├── core/
│   ├── domain/
│   ├── infrastructure/providers/
│   ├── ports/
│   └── services/
├── tests/
│   ├── integration/
│   └── unit/
├── Dockerfile
├── Makefile
└── pyproject.toml
```

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/v1/healthz` | Basic healthcheck |
| `GET` | `/api/v1/vms` | List virtual machines |
| `POST` | `/api/v1/vms` | Create a new virtual machine |
| `GET` | `/api/v1/vms/{vm_id}` | Fetch a single virtual machine |
| `POST` | `/api/v1/vms/{vm_id}/actions` | Run a lifecycle action (`start`, `stop`, `reboot`) |
| `DELETE` | `/api/v1/vms/{vm_id}` | Delete a virtual machine |

## Example Requests

Create a VM:

```bash
curl -X POST http://localhost:8000/api/v1/vms \
  -H "Content-Type: application/json" \
  -d '{
    "name": "candidate-vm",
    "image_id": "ubuntu-22.04",
    "flavor_id": "m1.small",
    "network_ids": ["private-net"],
    "metadata": {"owner": "candidate"}
  }'
```

Stop a VM:

```bash
curl -X POST http://localhost:8000/api/v1/vms/<vm-id>/actions \
  -H "Content-Type: application/json" \
  -d '{"action": "stop"}'
```

## Local Development

### Prerequisites

- Python 3.12+
- `uv` for dependency management

### Setup

```bash
cp .env.example .env
make install
```

### Run the API

```bash
make run
```

Interactive docs will be available at:

- `http://localhost:8000/docs`
- `http://localhost:8000/openapi.json`

### Run Quality Checks

```bash
make check
```

## Configuration

Configuration is environment-driven:

| Variable | Default | Description |
| --- | --- | --- |
| `APP_NAME` | `OpenStack VM Lifecycle API` | Service title |
| `APP_ENV` | `local` | Runtime environment |
| `API_PREFIX` | `/api/v1` | API prefix |
| `PROVIDER_BACKEND` | `memory` | `memory` or `openstack` |
| `OPENSTACK_CLOUD` | empty | Cloud name from `clouds.yaml` |
| `OPENSTACK_REGION_NAME` | empty | OpenStack region override |
| `OPENSTACK_INTERFACE` | `public` | Interface passed to `openstacksdk` |

To exercise the real OpenStack adapter:

```bash
uv sync --extra dev --extra openstack
export PROVIDER_BACKEND=openstack
export OPENSTACK_CLOUD=<cloud-name>
make run
```

## Testing Strategy

- Unit tests cover service and lifecycle transition behavior.
- Integration tests cover the HTTP flow through the FastAPI app.
- The in-memory provider makes the tests deterministic and independent from external cloud infrastructure.

## SDLC and Engineering Choices

- Small, layered architecture with clear boundaries
- Environment-based configuration for twelve-factor friendliness
- Dependency injection for provider selection
- API error mapping with explicit domain exceptions
- Operational packaging via Docker and Make targets
- Documentation included for architecture and roadmap

## Assumptions

- Values design clarity and engineering depth over a full production deployment.
- A working prototype should be runnable without requiring OpenStack credentials.
- VM operations are synchronous for this exercise, even though a real OpenStack implementation should model them asynchronously.

## Future Work

The next tranche of work is outlined in [docs/roadmap.md](/Users/rakshith.bk/Documents/projects/rounds/openstack/docs/roadmap.md) and the architecture rationale is in [docs/architecture.md](/Users/rakshith.bk/Documents/projects/rounds/openstack/docs/architecture.md).
