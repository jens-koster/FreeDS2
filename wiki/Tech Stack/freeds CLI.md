---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# freeds CLI

> **FreeDS infrastructure** · Decided

## What it is
The FreeDS command-line tool, written in Python.

## Role in FreeDS
- Creates the cluster with [[k3d]].
- Bootstraps FreeDS: deploys and initialises [[OpenBao]] and [[External Secrets Operator]] before anything else (`freeds init`).
- Starts and stops stacks through [[Helmfile]].
- Lists the web UI links of running services.

## Rationale
- Bootstrapping OpenBao has to happen in a fixed order before other components can start; a CLI makes that one command.
- Thin wrapper over standard tools, much smaller than FreeDS1's setup code.

## Web UIs
None. The CLI lists the URLs of running web UIs.

## Configuration
| Setting | Value |
|---|---|
| Language | Python (typer) |
| Wraps | [[k3d]], [[Helmfile]], OpenBao bootstrap |

## Links
- [[Tech Stack]]
