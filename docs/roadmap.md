# Roadmap and Backlog

## Immediate Follow-Ups

1. Add request authentication, tenant scoping, and RBAC policy enforcement.
2. Persist VM metadata and operation history in PostgreSQL.
3. Convert lifecycle actions to asynchronous jobs with polling endpoints or webhooks.
4. Add structured logging, metrics, and tracing for operational visibility.
5. Expand provider coverage to include resize, rebuild, snapshot, and console access.

## Reliability and Platform Work

1. Add retries, circuit breaking, and timeout controls around OpenStack SDK calls.
2. Reconcile desired state against actual cloud state with periodic background workers.
3. Add idempotency keys for create and action requests.
4. Introduce rate limiting and admission controls.

## Delivery Backlog

1. CI pipeline for linting, typing, unit tests, and image builds.
2. Helm chart or Kustomize manifests for Kubernetes deployment.
3. OpenAPI client generation for internal consumers.
4. Contract tests against a DevStack environment.

