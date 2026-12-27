---
type: plugin
status: open
tags: [techstack, plugin, open]
---
# S3 Object Storage

> **Plugin** · Open: server not chosen

## What it is
Object storage with an S3-compatible API: files (objects) in buckets, accessed over HTTP.

## Role in FreeDS
- Shared data between services: source files, Delta tables, notebooks.
- Per-plugin buckets and users, with keys stored in [[OpenBao - Vault]].

## Rationale
- **Learning goal.** S3 is the standard storage layer of modern data platforms.
- In FreeDS1 it also solved sharing data with containers that could not mount host folders.

## Candidates
| Server | Notes |
|---|---|
| MinIO | Used in FreeDS1. Community edition is in maintenance mode; its console lost admin features in 2025. |
| Garage | Lightweight, actively maintained. Managed through CLI and admin API. |
| SeaweedFS | S3 plus filer and other interfaces. Heavier. |

## Web UIs
- S3 console: [http://s3.localhost](http://s3.localhost) (depends on the server chosen; Garage has no built-in UI)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `s3` |
| S3 API from host | [http://s3-api.localhost](http://s3-api.localhost) via [[Traefik - Ingress]] |
| S3 API in cluster | `http://<service>.s3.svc.cluster.local:<port>` |
| Container ports | MinIO: 9000 API, 9001 console · Garage: 3900 API, 3903 admin · SeaweedFS: 8333 API |
| Credentials | Per-plugin keys in [[OpenBao - Vault]] at `freeds/<plugin>/` |
| Storage | Persistent volume |

## Links
- https://min.io
- https://garagehq.deuxfleurs.fr
- https://github.com/seaweedfs/seaweedfs
- [[Tech Stack]]
