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
A plugin is a folder `plugins/<name>/` with:
- `plugin.yaml`: namespace, `infra` flag, `needs` (plugins it depends on), `stacks`, web UIs, the service account used for OpenBao access, and `ready` checks (`kubectl wait` conditions that `freeds up` waits for).
- Values files and, when needed, a FreeDS chart. The releases are declared in the root `helmfile.yaml.gotmpl`, each labelled `plugin=<name>` (infrastructure also `tier=infra`).

Infrastructure components use the same layout. Traefik is bundled with k3s and has no release; `cluster/traefik-config.yaml` customises it.

Chart versions are pinned in the helmfile.

| Plugin | Implementation |
|---|---|
| Vault | OpenBao Helm chart, single-node Raft, static auto-unseal |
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
A stack is a named set of plugins, declared by each member's `stacks:` in `plugin.yaml`. Stack names must differ from plugin names. The `freeds` CLI expands stacks and plugin `needs` into `helmfile sync -l plugin=<name> ...`; release ordering uses Helmfile `needs:`. Infrastructure is always deployed by `freeds init`.

| Stack | Plugins |
|---|---|
| `database` | postgres, pgadmin |

## Networking
- Services address each other by cluster DNS names.
- Web UIs are exposed through the Traefik ingress on `<service>.localhost`; browsers resolve `*.localhost` to 127.0.0.1, so no hosts-file edits and no UI port allocation.
- Traefik listens on host port 80. The S3 API (`s3-api.localhost`) and OpenBao API (`openbao.localhost`) also go through it.
- Non-HTTP services get standard host ports via k3d port mappings: Postgres 5432, Kafka 9092 (external listener).
- Namespaces: one per component, named after it; Traefik in `kube-system`. Operators run in their component's namespace (e.g. CloudNativePG in `postgres`). Web UI plugins run in the namespace of the component they serve.

## Configuration and secrets
- Non-secret configuration: ConfigMaps, injected with `envFrom`.
- Secrets: OpenBao is the source of truth, KV v2 mount `freeds`, one path per plugin (`freeds/<plugin>/...`).
- Per plugin, `freeds up` creates OpenBao policy `freeds-<plugin>` and Kubernetes auth role `<plugin>`, bound to the plugin's secrets service account. The shared chart `charts/plugin-secrets` creates that service account and a namespaced `SecretStore` (`openbao-<plugin>`), so each plugin can only reach its own path.
- Generated credentials: an External Secrets `Password` generator and a `PushSecret` with `updatePolicy: IfNotExists` write the password to OpenBao once. An `ExternalSecret` reads it back into the Kubernetes Secret the workload uses.
- Operator-managed resources (CloudNativePG databases and roles, Strimzi topics and users) read their credentials from these Secrets.

## Storage
- Persistent data: PersistentVolumeClaims via the k3s local-path provisioner.
- Shared data between services goes to S3.
- Per-plugin S3 buckets and users are created by a Helm hook Job; keys are stored in OpenBao.

## Bootstrap
`freeds init`:
1. Checks that `docker`, `k3d`, `kubectl`, `helm` and `helmfile` are installed and prints install commands for missing ones (it does not install them).
2. Creates the k3d cluster (`cluster/k3d.yaml`) and applies `cluster/traefik-config.yaml`.
3. Creates the OpenBao static unseal key (Secret `openbao-unseal-key`), deploys OpenBao, initialises it (root token and recovery key in Secret `openbao-root-token`), enables the `freeds` KV mount and Kubernetes auth. `bao` runs inside the pod via `kubectl exec`.
4. Deploys the remaining infrastructure: External Secrets Operator, Headlamp.

All commands are idempotent.
