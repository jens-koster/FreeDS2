---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# Helmfile - Stack Deployment

> **FreeDS infrastructure** · Decided

## What it is
A declarative file describing a set of [[Helm - Package Manager]] releases, their values and their order. One command installs or updates all of them.

## Role in FreeDS
- Defines every component as a release.
- Stacks are labels: `helmfile -l stack=spark apply` starts the Spark stack.
- Start order is declared with `needs:` (e.g. OpenBao before anything using secrets).

## Rationale
- Replaces FreeDS1's `stacks.yaml` and the custom code that ran Docker Compose in each plugin folder.
- Declarative and installs nothing in the cluster.
- Argo CD (GitOps with a web UI) was considered; it can be added later but is heavier than a lab needs.

## Web UIs
None.

## Configuration
| Setting | Value |
|---|---|
| Stack selection | Release label `stack=<name>` |
| Ordering | `needs:` between releases |
| Infrastructure | Always deployed, regardless of stack |

## Links
- https://github.com/helmfile/helmfile
- [[Tech Stack]]
