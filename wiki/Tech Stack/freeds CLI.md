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
- Checks that `docker`, `k3d`, `kubectl`, `helm`, `helmfile` are installed and prints install commands for missing ones (pacman/yay on Arch, brew on macOS, docs links otherwise).
- Creates the cluster with [[k3d - Local Cluster]].
- Bootstraps FreeDS: deploys and initialises [[OpenBao - Vault]] and [[External Secrets Operator - Secret Sync]] before anything else (`freeds init`).
- Starts and stops stacks through [[Helmfile - Stack Deployment]].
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
| Wraps | [[k3d - Local Cluster]], [[Helmfile - Stack Deployment]], OpenBao bootstrap |
| Run | `uv run freeds <command>` in the repo |
| Commands | `check`, `init`, `up`, `down`, `list`, `status`, `ui`, `creds`, `token`, `destroy` |
| Plugin metadata | `plugins/<name>/plugin.yaml`: namespace, infra flag, needs, stacks, UIs, secrets service account |

## Links
- [[Tech Stack]]
