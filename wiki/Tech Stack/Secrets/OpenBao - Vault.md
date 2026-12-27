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
| Static auto-unseal key in a Kubernetes Secret in the same cluster | Cloud KMS or HSM auto-unseal |
| Root token and recovery key in a Kubernetes Secret (`openbao-root-token`) | Root token revoked after setup; recovery keys split among operators |
| TLS disabled | TLS everywhere |
| Very long leases | Short leases, rotation, dynamic credentials |
| No audit log | Audit logging |

## Web UIs
- OpenBao UI: [http://openbao.localhost/ui](http://openbao.localhost/ui)

## Configuration
| Setting | Value |
|---|---|
| Namespace | `openbao` |
| Container port | 8200 (API and UI) |
| Host access | [http://openbao.localhost](http://openbao.localhost) via [[Traefik - Ingress]] |
| Chart | `openbao/openbao` 0.30.9 (OpenBao 2.7) |
| In cluster | `http://openbao.openbao.svc:8200` |
| Storage | Raft, single node, 1Gi persistent volume |
| Unseal | Static seal (`seal "static"`), 32-byte hex key from Secret `openbao-unseal-key` mounted at `/openbao/unseal/key` |
| Root token | Secret `openbao-root-token` in `openbao`; `freeds creds openbao` |
| Auth for services | Kubernetes auth method |
| Secret paths | KV v2 mount `freeds`, `freeds/<plugin>/...` |
| Per plugin | Policy `freeds-<plugin>` and Kubernetes auth role `<plugin>`, created by `freeds up` |
| Bootstrap | `freeds init`, running `bao` inside the pod via `kubectl exec` |

## Links
- https://openbao.org
- [[Tech Stack]]
