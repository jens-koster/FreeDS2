---
type: plugin
status: decided
tags: [techstack, plugin]
---
# PostgreSQL (CloudNativePG)

> **Plugin** · Decided

## What it is
PostgreSQL is an open-source relational database. CloudNativePG is a Kubernetes operator that runs and manages PostgreSQL clusters.

## Role in FreeDS
- Database for services that need one (e.g. [[Airflow - Orchestration]] metadata, the Spark Hive metastore) and for labs.
- Databases and users are declared in configuration; the operator creates them, with passwords from [[OpenBao - Vault]].

## Rationale
- **PostgreSQL:** carried over from FreeDS1; the most widely used open-source database and required by several other components.
- **CloudNativePG:** declarative databases and users replace FreeDS1's custom provisioning code. Maintained CNCF project; avoids Bitnami charts.

## Web UIs
- pgAdmin: [http://pgadmin.localhost](http://pgadmin.localhost), provided by the separate plugin [[pgAdmin - Postgres UI]]

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `postgres` (operator and database cluster) |
| Container port | 5432 |
| Host access | `localhost:5432` (LoadBalancer service, k3d port mapping) |
| In cluster | `<cluster>-rw.postgres.svc.cluster.local:5432` (CloudNativePG read-write service) |
| Credentials | Admin and per-plugin users in [[OpenBao - Vault]] at `freeds/<plugin>/` |
| Storage | Persistent volume |

## Links
- https://www.postgresql.org
- https://cloudnative-pg.io
- [[Tech Stack]]
