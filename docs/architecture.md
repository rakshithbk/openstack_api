# Architecture and Design

## Context

This repository implements a proof-of-concept REST API for managing OpenStack virtual machine lifecycle operations. The goal is to show production-minded API design, Python engineering practices, and a sensible path from prototype to a real control-plane service.

## Design Priorities

1. Keep the external API stable while allowing the infrastructure implementation to change.
2. Make the proof-of-concept runnable without requiring an OpenStack lab.
3. Create a clear seam for replacing the in-memory provider with `openstacksdk`.
4. Keep the codebase small enough for a take-home review while still reflecting SDLC discipline.

## Layering

- `api`: FastAPI routes, request/response schemas, and dependency injection.
- `services`: application orchestration and use-case methods.
- `ports`: provider interface that defines the compute capability contract.
- `infrastructure/providers`: implementation details for the in-memory and OpenStack-backed providers.
- `domain`: lifecycle entities, status enums, and business exceptions.
- `core`: environment-driven application settings.

This keeps OpenStack-specific details out of the HTTP handlers and avoids hard-coding SDK calls across the service.

## Provider Strategy

Two providers are included:

- `InMemoryComputeProvider`: powers the working prototype and tests.
- `OpenStackSDKComputeProvider`: a thin adapter around `openstacksdk` for real deployment integration.

The in-memory provider makes it possible to demonstrate the full lifecycle API locally with deterministic behavior. The OpenStack adapter documents how the real backend would be wired without forcing reviewers to have cloud credentials.

## API Shape

The API uses resource-oriented endpoints for VM CRUD plus an action endpoint for imperative lifecycle events:

- `POST /api/v1/vms`
- `GET /api/v1/vms`
- `GET /api/v1/vms/{vm_id}`
- `POST /api/v1/vms/{vm_id}/actions`
- `DELETE /api/v1/vms/{vm_id}`

Using a dedicated `actions` endpoint keeps the resource model simple while preserving room for future actions such as resize, rebuild, shelve, rescue, or snapshot.

## Error Handling

Domain exceptions are translated to HTTP responses in one place:

- `VmNotFoundError` -> `404`
- `InvalidVmTransitionError` -> `409`
- `ProviderConfigurationError` -> `500`
- generic `VmError` -> `400`

This keeps route handlers concise and ensures consistent client-facing error responses.

## Tradeoffs

- Persistence is intentionally omitted to stay within the take-home scope. In production, VM records, request auditing, and reconciliation state would live in a database.
- Authentication and RBAC are documented but not implemented. In a real platform service, this API should sit behind federated identity and policy enforcement.
- Long-running tasks are modeled synchronously for demo simplicity. A production version would likely expose operation resources or asynchronous job tracking.

## Production Evolution

Natural next steps:

1. Persist VM records and request history in PostgreSQL.
2. Add async workflow orchestration for long-running OpenStack operations.
3. Add authn/authz, request correlation, metrics, and structured logging.
4. Introduce reconciliation loops to handle eventual consistency and drift between the API store and OpenStack.

