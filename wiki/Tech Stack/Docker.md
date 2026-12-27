---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Docker

> **FreeDS infrastructure** · Decided

## What it is
A container runtime: it runs applications in isolated containers built from images.

## Role in FreeDS
- Runs the Kubernetes nodes: [[k3d - Local Cluster]] starts each [[Kubernetes (k3s)|k3s]] node as a Docker container.
- Builds the custom FreeDS images (e.g. the Spark/Jupyter image).

## Rationale
- k3d requires it.
- Available on Linux and Mac, which keeps FreeDS cross-platform.
- Already the foundation of FreeDS1, so no new host dependency.

## Web UIs
None.

## Configuration
| Setting | Value |
|---|---|
| Requirement | Docker Engine (Linux) or Docker Desktop/OrbStack (Mac) |
| Used by | [[k3d - Local Cluster]] nodes, image builds |

## Links
- https://www.docker.com
- [[Tech Stack]]
