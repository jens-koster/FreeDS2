---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Kubernetes (k3s)

> **FreeDS infrastructure** · Decided

## What it is
Kubernetes is a container orchestrator: it runs services, restarts them, connects them on a shared network, and manages their configuration, secrets and storage. k3s is a lightweight, certified Kubernetes distribution packaged as a single binary.

## Role in FreeDS
Runs every FreeDS service. Provides:
- Service discovery: services reach each other by name through cluster DNS.
- Configuration and secrets: ConfigMaps and Secrets injected into containers.
- Persistent storage: volumes through the built-in local-path provisioner.
- Ingress: [[Traefik - Ingress]] is bundled.
- LoadBalancer services: exposes non-web services (Postgres, Kafka) on host ports.

## Rationale
- **Replaces FreeDS1 plumbing.** FreeDS1 needed a manually created Docker network, hosts-file edits, a global port registry and a custom tool to run compose files in order. Kubernetes provides these natively.
- **Operators.** Databases, Kafka topics and users can be declared as configuration and created by operators, instead of custom provisioning code.
- **No Docker-in-Docker.** In FreeDS1, Airflow starting containers from inside a container could not mount host folders. On Kubernetes, Airflow starts ordinary pods with the same configuration and volumes.
- **Realistic.** Kubernetes is how data platforms are commonly run, so the lab teaches transferable skills.
- **k3s specifically:** small memory footprint, leaving resources for the data services, and it includes Traefik and a LoadBalancer implementation.

## Web UIs
- Cluster UI: [[Headlamp - Kubernetes UI]] at [http://headlamp.localhost](http://headlamp.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Distribution | k3s, created by [[k3d - Local Cluster]] |
| Namespaces | One per component, named after it (e.g. `postgres`, `kafka`); Traefik in `kube-system` |
| Service DNS | `<service>.<namespace>.svc.cluster.local` |
| Storage | `local-path` storage class (k3s default) |
| Ingress | [[Traefik - Ingress]] |

## Links
- https://kubernetes.io
- https://k3s.io
- [[Tech Stack]]
