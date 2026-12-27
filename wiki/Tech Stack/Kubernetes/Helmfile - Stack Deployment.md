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
- Releases carry a `plugin=<name>` label; `freeds up <stack>` expands a stack to `helmfile sync -l plugin=<a> -l plugin=<b>`.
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
| File | `helmfile.yaml.gotmpl` in the repo root |
| Release labels | `plugin=<name>` on every release; `tier=infra` on infrastructure |
| Stack selection | Stacks are defined in `plugins/<name>/plugin.yaml`; the [[freeds CLI]] expands them to `-l plugin=<name>` selectors |
| Command | `helmfile sync` (no helm-diff plugin needed) |
| Ordering | `needs:` between releases |
| Infrastructure | Always deployed, regardless of stack |

## Links
- https://github.com/helmfile/helmfile
- [[Tech Stack]]
