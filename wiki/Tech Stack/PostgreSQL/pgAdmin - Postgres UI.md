---
type: plugin
status: decided
tags: [techstack, plugin]
---
# pgAdmin - Postgres UI

> **Plugin** · Decided

## What it is
pgAdmin 4 is the official web-based administration tool for PostgreSQL.

## Role in FreeDS
- Manage and troubleshoot [[PostgreSQL (CloudNativePG)|PostgreSQL]]: databases, roles, schemas, queries, backup and restore.
- Server dashboard for troubleshooting: sessions, locks, prepared transactions, server activity; cancel or terminate sessions; EXPLAIN plans.
- The FreeDS Postgres server is pre-registered, so it is connected on first login.

## Rationale
- Official PostgreSQL tool with the most complete troubleshooting features among free web UIs.
- Official `dpage/pgadmin4` image; no Bitnami.
- Separate plugin so Postgres can run without it.

## Web UIs
- pgAdmin: [http://pgadmin.localhost](http://pgadmin.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `postgres` |
| Container port | 80 |
| Host access | [http://pgadmin.localhost](http://pgadmin.localhost) via [[Traefik - Ingress]] |
| Connects to | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] read-write service |
| Credentials | Login in [[OpenBao - Vault]] at `freeds/pgadmin/` |
| Server registration | `servers.json` |
| Depends on | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] |

## Links
- https://www.pgadmin.org
- [[Tech Stack]]
