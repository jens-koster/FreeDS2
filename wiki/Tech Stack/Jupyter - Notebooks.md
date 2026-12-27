---
type: plugin
status: decided
tags: [techstack, plugin]
---
# Jupyter - Notebooks

> **Plugin** · Decided

## What it is
A notebook server: interactive documents mixing code, output and text.

## Role in FreeDS
- Notebook server for working with [[Spark]]; VS Code can connect to it as a remote kernel.
- Built on the same image as Spark, so the notebook runs with exactly the cluster's Spark, Java and Python versions.
- Notebook runner (papermill) for running parameterised notebooks from [[Airflow - Orchestration]], with input and output notebooks on S3.

## Rationale
- Carried over from FreeDS1.
- Spark breaks on version mismatches; sharing one image is the reliable way to avoid them.
- Parameterised notebooks run by a scheduler resemble how Databricks runs notebooks.

## Web UIs
- JupyterLab: [http://jupyter.localhost](http://jupyter.localhost)
- Spark UI of the notebook's driver: [http://spark.localhost](http://spark.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `jupyter` |
| Container port | 8888 |
| Host access | [http://jupyter.localhost](http://jupyter.localhost) via [[Traefik - Ingress]]; also usable as a remote kernel from VS Code |
| Image | Custom FreeDS image, shared with [[Spark]] |
| Notebooks for runner | On [[S3 Object Storage\|S3]] |

## Links
- https://jupyter.org
- https://papermill.readthedocs.io
- [[Tech Stack]]
