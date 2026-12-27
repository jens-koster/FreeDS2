---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Traefik - Ingress

> **FreeDS infrastructure** · Decided

## What it is
A reverse proxy and Kubernetes ingress controller: it routes incoming HTTP requests to services based on hostname and path.

## Role in FreeDS
Exposes every web UI at `http://<service>.localhost` (e.g. `spark.localhost`, `airflow.localhost`).

## Rationale
- **No port conflicts.** FreeDS1 kept a registry of unique UI ports (8001–8099). With hostname routing, all UIs share one port.
- **No hosts-file edits.** Browsers resolve `*.localhost` to 127.0.0.1 automatically.
- **Bundled with k3s**, so no extra installation.

## Web UIs
- Traefik dashboard: [http://traefik.localhost](http://traefik.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `kube-system` (k3s default) |
| Host port | 80 |
| URL convention | `http://<name>.localhost` |
| Routes | See the web UI table in [[Tech Stack]] |

## Links
- https://traefik.io
- [[Tech Stack]]
