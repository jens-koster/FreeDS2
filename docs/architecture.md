# Architecture

## Purpose
A local data stack for learning. Each service is configured once so it can be started and used immediately with the rest of the stack, with sample data available. Services that exist mainly for learning (S3, the vault) are part of the stack on purpose.

## Overview
FreeDS2 runs on a local Kubernetes cluster (k3d: k3s in Docker). Each plugin is deployed with Helm; Helmfile composes plugins into stacks. A Python CLI (`freeds`) wraps cluster creation, bootstrap and stack operations.

```
freeds CLI ──> k3d cluster ──> Helmfile ──> Helm releases (one per plugin)
                                  │
             infrastructure: OpenBao, External Secrets Operator, Headlamp
                                  │
             plugins: S3, Postgres, Kafka, Spark, Jupyter, Airflow, ...
```

FreeDS infrastructure (always present): Docker, k3s via k3d, Traefik, Helm, Helmfile, OpenBao, External Secrets Operator, Headlamp, `freeds` CLI. Everything else is a plugin.

## Plugins
A plugin is a Helm chart (usually wrapping an upstream chart) plus FreeDS metadata: UI links, dependencies and stack membership.

| Plugin | Implementation |
|---|---|
| Vault | OpenBao Helm chart, Raft storage, auto-unseal |
| Secrets sync | External Secrets Operator |
| S3 | Object storage server (choice open, see decisions) |
| Postgres | CloudNativePG operator |
| pgAdmin | pgAdmin 4, Postgres web UI |
| Kafka | Strimzi operator, KRaft mode, AKHQ/Kafdrop UI |
| Spark | Spark on Kubernetes (operator vs native open, see decisions) |
| Jupyter | Same image as Spark; runs the Spark driver in-cluster |
| Airflow | Official Apache Airflow Helm chart, KubernetesExecutor |
| Cluster UI | Headlamp |

## Stacks
A stack is a named set of plugins, selected by Helmfile labels (e.g. `helmfile -l stack=spark apply`). Ordering uses Helmfile `needs:`. Infrastructure is always deployed.

## Networking
- Services address each other by cluster DNS names.
- Web UIs are exposed through the Traefik ingress on `<service>.localhost`; browsers resolve `*.localhost` to 127.0.0.1, so no hosts-file edits and no UI port allocation.
- Traefik listens on host port 80. The S3 API (`s3-api.localhost`) and OpenBao API (`openbao.localhost`) also go through it.
- Non-HTTP services get standard host ports via k3d port mappings: Postgres 5432, Kafka 9092 (external listener).
- Namespaces: one per component, named after it; Traefik in `kube-system`. Operators run in their component's namespace (e.g. CloudNativePG in `postgres`). Web UI plugins run in the namespace of the component they serve.

## Configuration and secrets
- Non-secret configuration: ConfigMaps, injected with `envFrom`.
- Secrets: OpenBao is the source of truth, with one path and policy per plugin (`freeds/<plugin>/...`). Pods authenticate with OpenBao's Kubernetes auth. External Secrets Operator syncs secrets into Kubernetes Secrets.
- Generated credentials (admin and plugin users) are created by the External Secrets Operator password generator and pushed to OpenBao.
- Operator-managed resources (CloudNativePG databases and roles, Strimzi topics and users) read their credentials from these Secrets.

## Storage
- Persistent data: PersistentVolumeClaims via the k3s local-path provisioner.
- Shared data between services goes to S3.
- Per-plugin S3 buckets and users are created by a Helm hook Job; keys are stored in OpenBao.

## Bootstrap
`freeds init` checks that `docker`, `k3d`, `helm`, `helmfile` and `kubectl` are installed (it does not install them), creates the k3d cluster, deploys and initialises OpenBao, and deploys External Secrets Operator before any other plugin.
