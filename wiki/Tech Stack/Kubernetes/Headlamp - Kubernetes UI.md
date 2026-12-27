---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Headlamp - Kubernetes UI

> **FreeDS infrastructure** · Decided

## What it is
A web UI for Kubernetes clusters: browse workloads, logs, events, configuration and resources.

## Role in FreeDS
Runs in the cluster and is reachable through [[Traefik - Ingress]]. Shows what is running and why something fails.

## Rationale
- Makes the cluster visible to users who are learning data tools rather than Kubernetes.
- Easier to start with than command-line tools; k9s remains an option in the terminal.

## Web UIs
- Headlamp: [http://headlamp.localhost](http://headlamp.localhost)

## Configuration
| Setting | Value |
|---|---|
| Namespace | `headlamp` |
| Container port | 4466 |
| Host access | [http://headlamp.localhost](http://headlamp.localhost) via [[Traefik - Ingress]] |
| Chart | `headlamp/headlamp` 0.47.0 |
| Login | Token for service account `headlamp-admin` (cluster-admin): `freeds token` |

## Links
- https://headlamp.dev
- [[Tech Stack]]
