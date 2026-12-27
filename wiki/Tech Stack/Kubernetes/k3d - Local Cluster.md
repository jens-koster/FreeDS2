---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# k3d - Local Cluster

> **FreeDS infrastructure** · Decided

## What it is
A tool that runs [[Kubernetes (k3s)|k3s]] clusters inside [[Docker]] containers.

## Role in FreeDS
- Creates and deletes the local FreeDS cluster.
- Maps host ports to the cluster (web UIs via [[Traefik - Ingress]], plus fixed ports for non-web services).
- Provides a local image registry for custom FreeDS images.

## Rationale
- Only needs Docker, so it works on Linux and Mac.
- A cluster is created or deleted with one command, which suits a lab that is rebuilt often.
- Built-in local registry: custom images don't need a public registry.
- Does not install anything on the host system, unlike running k3s directly.

Alternatives considered:
- **kind:** no ingress or LoadBalancer support out of the box.
- **minikube:** heavier; often runs in a VM.
- **k3s on the host:** Linux only and modifies the host system.

## Web UIs
None.

## Configuration
| Setting | Value |
|---|---|
| Cluster name | `freeds` (kube context `k3d-freeds`) |
| Config file | `cluster/k3d.yaml` |
| Nodes | 1 server, 0 agents |
| Host port 80 | [[Traefik - Ingress]] (all web UIs, S3 API, OpenBao API) |
| Host port 5432 | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] (LoadBalancer service via k3s ServiceLB) |
| Host port 9092 | [[Kafka (Strimzi)\|Kafka]] external listener (planned) |
| Image registry | Local k3d registry; name and port not decided |

## Links
- https://k3d.io
- [[Tech Stack]]
