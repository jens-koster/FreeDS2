# Decisions

Current decisions only. Edit in place when a decision changes.

## Decided
| Topic | Decision | Reason |
|---|---|---|
| Repository | Single monorepo `FreeDS2`, GPL-3.0 | One place for platform, plugins and docs. |
| Container orchestration | Kubernetes, local cluster with k3d | Replaces FreeDS1's custom networking, hosts-file, port registry and compose orchestration. |
| Deployment | Helm charts per plugin, composed with Helmfile | Declarative, no in-cluster component; stacks map to labels. |
| Web UI access | Traefik ingress on `*.localhost` | No hosts-file edits, no UI port conflicts. |
| Vault | OpenBao kept, source of truth for secrets | Learning goal; realistic production pattern. |
| Secrets in pods | External Secrets Operator syncing OpenBao into Kubernetes Secrets | Charts consume plain Secrets; same pattern works with cloud secret managers. |
| Config server | Dropped; non-secret config in ConfigMaps | Kubernetes provides config injection. |
| S3 | Kept, as a plugin | Learning goal; shared data between services. |
| Infrastructure vs plugins | Infrastructure: Docker, k3s/k3d, Traefik, Helm, Helmfile, OpenBao, External Secrets Operator, Headlamp, `freeds` CLI. All else are plugins. | Defines what is always present. |
| Redis, devpi | Not included | No current need. |
| Human docs | Obsidian vault in `wiki/`, kept up to date with every tech stack change | Human-facing reference, separate from agent docs. |
| Web UI URLs | `http://<name>.localhost` via Traefik on host port 80 | One port for all UIs, no hosts-file edits. |
| Host ports for non-web services | Standard ports: Postgres 5432, Kafka 9092 | Familiar defaults for host tools. |
| Namespaces | One per component, named after it; Traefik stays in `kube-system` | Clear separation per component. |
| Postgres | CloudNativePG; operator and database cluster both in namespace `postgres` | Declarative databases and roles; one namespace per component. |
| Postgres web UI | pgAdmin 4 (official `dpage/pgadmin4` image), separate plugin in namespace `postgres` | Official PostgreSQL admin tool; server dashboard for troubleshooting (sessions, locks, activity); server pre-registered via `servers.json`. |
| Plugin web UIs | Separate plugins, deployed in the namespace of the component they serve | Optional; can be started independently. |
| CLI prerequisites | `freeds` checks that `docker`, `k3d`, `helm`, `helmfile`, `kubectl` are installed; it does not install them | Installation is OS-specific; keep the CLI thin. |
| Plugin metadata and stacks | `plugins/<name>/plugin.yaml`; stacks declared there, expanded by the CLI into `plugin=<name>` helmfile selectors | One place per plugin; a plugin can be in several stacks. |
| Secret access per plugin | Namespaced `SecretStore` per plugin with its own OpenBao role and policy | Each plugin reads only `freeds/<plugin>/`, matching the one-policy-per-plugin rule. |
| OpenBao unseal | Static seal, key in a Kubernetes Secret; root token in a Kubernetes Secret | Lab shortcut; survives restarts without manual unseal. Production practice in the OpenBao wiki page. |
| Chart versions | Pinned in `helmfile.yaml.gotmpl` | Reproducible installs. |
| Kafka | Strimzi, KRaft mode | Declarative topics and users. |
| Airflow | Official Apache Airflow chart, KubernetesExecutor | Removes Docker-in-Docker and the Celery/Redis requirement. |
| Spark driver | Runs in-cluster (Jupyter pod on the Spark image) | Avoids host/cluster version and networking mismatches. |
| Chart sources | No Bitnami charts or images | Free Bitnami catalog moved to legacy in 2025. |
| Tooling | Python, `uv`, `ruff`, `pytest`, `typer`, `loguru`, `src/` layout | Project standard. |
| Agent docs | `AGENTS.md` in root; docs in `docs/`; skills and memory in `.agents/` | Agent-agnostic and versioned in git. |

## Open
| Topic | Options |
|---|---|
| S3 server | MinIO (community edition in maintenance mode), Garage, SeaweedFS |
| Spark on Kubernetes | Kubeflow Spark Operator, or Spark's native Kubernetes mode |
| k3d image registry | Name and port |
| Vault production practices | Which of TLS, audit logging, short leases, dynamic database credentials to enable in the lab |
