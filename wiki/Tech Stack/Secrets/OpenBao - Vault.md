---
type: infrastructure
status: decided
tags: [techstack, infrastructure]
---
# OpenBao - Vault

> **FreeDS infrastructure** · Decided

## What it is
An open-source secrets manager, a community fork of HashiCorp Vault under the Linux Foundation. It stores secrets, controls access with policies, and can issue short-lived credentials.

## Role in FreeDS
- Source of truth for all secrets: admin passwords, plugin users, S3 keys.
- One path and policy per plugin (`freeds/<plugin>/...`).
- Services authenticate with OpenBao's Kubernetes auth method.
- [[External Secrets Operator - Secret Sync]] delivers secrets to services.

## Rationale
- **Learning goal.** Working with a vault is part of what FreeDS teaches.
- **Realistic pattern.** A central vault synced into Kubernetes Secrets is common in production.
- Carried over from FreeDS1.

## Lab vs production
FreeDS runs OpenBao with lab shortcuts:

| FreeDS | Production |
|---|---|
| Single replica | 3+ replicas, Raft HA |
| Auto-unseal key in a file on the same disk | Cloud KMS or HSM auto-unseal |
| TLS disabled | TLS everywhere |
| Very long leases | Short leases, rotation, dynamic credentials |
| No audit log | Audit logging |

## Web UIs
- OpenBao UI: [http://openbao.localhost/ui](http://openbao.localhost/ui)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `openbao` |
| Container port | 8200 (API and UI) |
| Host access | [http://openbao.localhost](http://openbao.localhost) via [[Traefik - Ingress]] |
| Storage | Raft, on a persistent volume |
| Unseal | Auto-unseal, key file on the same volume |
| Auth for services | Kubernetes auth method |
| Secret paths | `freeds/<plugin>/...`, one policy per plugin |

## Links
- https://openbao.org
- [[Tech Stack]]
