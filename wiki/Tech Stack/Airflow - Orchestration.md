---
type: plugin
status: decided
tags: [techstack, plugin]
---
# Airflow - Orchestration

> **Plugin** · Decided

## What it is
Apache Airflow is a workflow orchestrator: pipelines are written as Python DAGs and run on a schedule.

## Role in FreeDS
- Orchestrates lab pipelines, e.g. running [[Jupyter - Notebooks]] notebooks and [[Spark]] jobs.
- Installed with the official Apache Airflow Helm chart, using the KubernetesExecutor: each task runs as its own pod.
- Metadata database on [[PostgreSQL (CloudNativePG)|PostgreSQL]].

## Rationale
- **Airflow:** carried over from FreeDS1; the most widely used open-source orchestrator.
- **KubernetesExecutor:** task pods get the same configuration, secrets and storage as other services, which removes FreeDS1's Docker-in-Docker problem. It also removes the need for Celery and Redis.
- **Official chart:** maintained by the Airflow project; avoids Bitnami charts.

## Web UIs
- Airflow UI: [http://airflow.localhost](http://airflow.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `airflow` |
| Container port | 8080 (API server / UI) |
| Host access | [http://airflow.localhost](http://airflow.localhost) via [[Traefik - Ingress]] |
| Executor | KubernetesExecutor |
| Metadata DB | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] |
| Credentials | Admin user in [[OpenBao - Vault]] at `freeds/airflow/` |

## Links
- https://airflow.apache.org
- [[Tech Stack]]
