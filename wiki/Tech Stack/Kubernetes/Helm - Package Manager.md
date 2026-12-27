---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Helm - Package Manager

> **FreeDS infrastructure** · Decided

## What it is
The Kubernetes package manager. A Helm chart is a templated set of Kubernetes manifests; installing it with a set of values creates a release.

## Role in FreeDS
Each component is installed as a Helm chart. A FreeDS plugin is a chart, usually wrapping an upstream chart, with FreeDS defaults and metadata (UI links, dependencies).

## Rationale
- Most components (OpenBao, Airflow, CloudNativePG, Strimzi, ...) publish official Helm charts, so FreeDS configures rather than writes deployments.
- Standard way to package Kubernetes applications, so plugins are shareable.
- Bitnami charts and images are avoided: their free catalog was moved to a legacy repository in 2025.

## Web UIs
None.

## Configuration
| Setting | Value |
|---|---|
| Charts | One per component; FreeDS charts wrap upstream charts |
| Releases | Managed by [[Helmfile - Stack Deployment]] |

## Links
- https://helm.sh
- [[Helmfile - Stack Deployment]]
- [[Tech Stack]]
