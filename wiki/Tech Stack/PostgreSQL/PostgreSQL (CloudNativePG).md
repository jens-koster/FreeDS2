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
| Setting | Value |
|---|---|
| Namespace | `postgres` (operator and database cluster) |
| Charts | `cnpg/cloudnative-pg` 0.30.0 (operator 1.31); FreeDS chart `plugins/postgres/chart` |
| Version | PostgreSQL 19 (operator default image) |
| Container port | 5432 |
| Host access | `localhost:5432` (LoadBalancer service, k3d port mapping) |
| In cluster | `postgres-rw.postgres.svc:5432` (read-write), `postgres-ro`, `postgres-r` |
| Database | `freeds`, owner `freeds` |
| Credentials | [[OpenBao - Vault]]: superuser `postgres` at `freeds/postgres/admin`, user `freeds` at `freeds/postgres/freeds`; `freeds creds postgres` |
| Storage | 5Gi persistent volume |

## Links
- https://www.postgresql.org
- https://cloudnative-pg.io
- [[Tech Stack]]
