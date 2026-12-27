---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# External Secrets Operator - Secret Sync

> **FreeDS infrastructure** · Decided

## What it is
A Kubernetes operator that copies secrets from an external store (OpenBao, Vault, cloud secret managers) into Kubernetes Secrets, and keeps them in sync.

## Role in FreeDS
- Syncs secrets from [[OpenBao - Vault]] into Kubernetes Secrets that services read as environment variables.
- Generates passwords and pushes them to OpenBao, replacing FreeDS1's custom account provisioning.

## Rationale
- Charts only consume plain Kubernetes Secrets; none needs to talk to the vault.
- The same setup works with AWS, GCP and Azure secret managers, so the skill transfers.
- Widely used in production.

## Web UIs
None.

## Configuration
| Setting | Value |
|---|---|
| Namespace | `external-secrets` |
| Chart | `external-secrets/external-secrets` 3.0.0 |
| Secret store | One `SecretStore` per plugin (`openbao-<plugin>`), logging in to [[OpenBao - Vault]] with the plugin's service account and role; access limited to `freeds/<plugin>/` |
| Output | Kubernetes Secrets in each plugin's namespace |
| Password generation | `Password` generator + `PushSecret` (`updatePolicy: IfNotExists`): generated once, never overwritten |
| Shared chart | `charts/plugin-secrets` (service account, SecretStore, generated passwords) |

## Links
- https://external-secrets.io
- [[Tech Stack]]
