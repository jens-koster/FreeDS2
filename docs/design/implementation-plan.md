# Implementation plan: first milestone

Scope: FreeDS infrastructure plus the Postgres and pgAdmin plugins. Other plugins come later.

## 1. Python project
- `pyproject.toml` (uv), `src/freeds/`, `tests/freeds/`, ruff config.
- typer CLI; external tools (`k3d`, `helm`, `helmfile`, `kubectl`) called as subprocesses; loguru logging.
- Prerequisite check for `docker`, `k3d`, `helm`, `helmfile`, `kubectl`. Check only; no installation.

## 2. Cluster
- k3d config file in the repo: one server, host port 80 to Traefik, host port 5432 to the load balancer.
- k3s bundled Traefik and local-path provisioner.

## 3. Helmfile layout
- Root `helmfile.yaml.gotmpl`; one folder per plugin under `plugins/<name>/` (wrapper chart and values).
- Labels: `tier=infra` for infrastructure, `stack=<name>` for stacks. Ordering with `needs:`.

## 4. OpenBao (infrastructure)
- Upstream `openbao/openbao` chart, standalone, Raft storage, namespace `openbao`, ingress `openbao.localhost`.
- Bootstrap by the CLI (through `kubectl exec`, no local `bao` binary): init, unseal setup, KV v2 at `freeds/`, Kubernetes auth method, one policy per plugin.
- Auto-unseal mechanism (key file on the volume) to be confirmed against the OpenBao docs in the OpenBao design doc.

## 5. External Secrets Operator (infrastructure)
- Upstream chart, namespace `external-secrets`.
- `ClusterSecretStore` pointing at OpenBao, using Kubernetes auth.

## 6. Headlamp (infrastructure)
- Upstream chart, namespace `headlamp`, ingress `headlamp.localhost`. CLI prints a login token.

## 7. Postgres plugin
- CloudNativePG operator chart and a FreeDS chart, both in namespace `postgres`:
  - `Cluster` with one instance.
  - ESO password generator and `PushSecret` writing the admin password to OpenBao `freeds/postgres/admin`.
  - `ExternalSecret` creating the Kubernetes Secret CloudNativePG reads.
  - Additional `LoadBalancer` service on 5432 for `localhost:5432`.
- Databases and roles declared with CloudNativePG `Database` resources and managed roles.

## 8. pgAdmin plugin
- Separate plugin, official `dpage/pgadmin4` image, namespace `postgres`, ingress `pgadmin.localhost`.
- Login credentials generated into OpenBao `freeds/pgadmin/`.
- Postgres server pre-registered via `servers.json`.
- Depends on the Postgres plugin.

## 9. CLI commands
| Command | Action |
|---|---|
| `freeds init` | Prerequisite check, cluster, infrastructure, OpenBao bootstrap |
| `freeds up <stack\|plugin>` | Deploy a stack or plugin |
| `freeds down <stack\|plugin>` | Remove a stack or plugin |
| `freeds status` | Show deployed plugins and their state |
| `freeds ui` | List web UI URLs |
| `freeds creds <plugin>` | Read a plugin's credentials from OpenBao |
| `freeds destroy` | Delete the cluster |

## 10. Tests
- Unit: CLI commands with subprocess calls mocked.
- Integration (marker `integration`): create cluster, `init`, `up postgres pgadmin`, connect to `localhost:5432` with credentials from OpenBao, check `pgadmin.localhost` responds, tear down.

## 11. Docs
- Design docs per component in `docs/design/` as they are built.
- Update `docs/decisions.md`, `docs/architecture.md` and the wiki with verified values.
