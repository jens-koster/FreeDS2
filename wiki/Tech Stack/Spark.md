---
type: plugin
status: open
tags: [techstack, plugin, open]
---
# Spark

> **Plugin** · Open: deployment mode not chosen

## What it is
Apache Spark is a distributed data processing engine for batch and streaming workloads, used from Python through PySpark.

## Role in FreeDS
- Processes data on [[S3 Object Storage|S3]] and stores Delta tables there, with a Hive metastore on [[PostgreSQL (CloudNativePG)|PostgreSQL]].
- The Spark driver runs in the [[Jupyter - Notebooks]] pod, on the same image as the executors.

## Rationale
- **Spark:** carried over from FreeDS1, where the Wikipedia pageviews lab mimics Databricks: notebooks, Spark, Delta tables on S3.
- **Driver in the cluster:** Spark requires identical versions, hostnames and paths on the driver and the executors. Running the driver on the host proved unreliable in FreeDS1.

## Candidates
| Deployment mode | Notes |
|---|---|
| Kubeflow Spark Operator | Spark jobs declared as Kubernetes resources. |
| Spark native Kubernetes mode | The driver starts executor pods directly. |

## Web UIs
- Spark UI: [http://spark.localhost](http://spark.localhost) (UI of the driver running in [[Jupyter - Notebooks]])

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `spark` |
| Driver UI port | 4040 |
| Data | Delta tables on [[S3 Object Storage\|S3]] |
| Metastore | Hive metastore on [[PostgreSQL (CloudNativePG)\|PostgreSQL]] |
| Image | Custom FreeDS image, shared with [[Jupyter - Notebooks]] |

## Links
- https://spark.apache.org
- https://github.com/kubeflow/spark-operator
- [[Tech Stack]]
