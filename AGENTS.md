# AGENTS.md

Instructions for any coding agent working in this repository. Agent-specific files (e.g. `CLAUDE.md`) only point here.

## Project
FreeDS2 is the next version of the Free Data Stack: a pluggable, local data stack for learning and experimenting with data tools. Services (Postgres, S3, Kafka, Spark, Airflow, ...) are plugins that are pre-configured to work together and can be started individually or as named stacks.

FreeDS1 (Docker Compose based) is cloned in `~/src/FreeDS1` for reference only. Do not modify it.

Learning is a primary goal: components may be included for their learning value even when not strictly needed (e.g. S3 and the OpenBao vault). Lab shortcuts are fine but should be documented against how it is done in production.

Repository: `github.com/jens-koster/FreeDS2` (public, GPL-3.0), default branch `main`.

## Where things live
| Path | Content |
|---|---|
| `src/freeds/` | The `freeds` CLI (Python). |
| `tests/` | pytest; `-m integration` runs end to end on a real k3d cluster. |
| `helmfile.yaml.gotmpl` | All Helm releases, labelled `plugin=<name>`. |
| `plugins/<name>/` | Plugin metadata (`plugin.yaml`), values and FreeDS charts. |
| `charts/` | Shared FreeDS charts (e.g. `plugin-secrets`). |
| `cluster/` | k3d cluster config and Traefik customisation. |
| `docs/architecture.md` | Current architecture. |
| `docs/decisions.md` | Current decisions and open questions. |
| `docs/design/` | Design documents for individual components. |
| `docs/guides/` | User and developer documentation. |
| `wiki/` | Obsidian vault for human readers (see below). |
| `.agents/skills/<name>/SKILL.md` | Agent skills. `.claude/skills` is a symlink to this folder. |
| `.agents/memory/` | Project memory for agents (see below). |

## Working with the user
- Ask when intent, requirements, a rationale or a classification is unclear. Do not invent or speculate.
- Give a recommendation rather than a survey of options.
- Keep answers brief and factual.
- Commit or push only when asked.

## Keeping instructions current
During and at the end of every session, record what was learned so the next session (with any agent) starts from it:
- Guidance on how to work, and project rules: `AGENTS.md`.
- Decisions and architecture: `docs/decisions.md`, `docs/architecture.md`, and the wiki.
- Other durable context: `.agents/memory/`.
Changed instructions replace the old ones; do not keep both.

## Documentation rules
- Docs describe the current state only. Update in place; no change history, no superseded entries. Git holds the history.
- When a decision changes, edit `docs/decisions.md` and every doc it affects in the same change.

## Wiki (`wiki/`)
Obsidian vault written for humans.
- Keep the wiki up to date: any change to the tech stack (components, decisions, config, ports, URLs) updates the affected wiki pages in the same change.
- Every component page states whether it is **FreeDS infrastructure** or a **plugin**, and whether the choice is decided or open.
- Tech stack pages contain: general information, role in FreeDS, rationale, web UIs and configuration (namespace, ports, host access, in-cluster address, credentials location).
- Every available GUI is a clickable link on the component's page, including GUIs that are separate plugins (e.g. Kafka UI is linked from the Kafka page). The Tech Stack page lists all UIs and host ports.
- Tech stack pages that provide the same basic service are grouped in a folder under `wiki/Tech Stack/` (currently `Kubernetes/`, `Kafka/`, `PostgreSQL/`, `Secrets/`).
- Page names are `<Product> - <Description>` when the product name does not say what it does (e.g. `OpenBao - Vault.md`).
- If a rationale or classification is unclear, ask the user instead of writing one.

## Project memory
All project-related memory goes in `.agents/memory/`, so it is versioned in git. Do not store project memory in agent-private locations.
- One fact per file, with frontmatter: `name`, `description`, `type` (`user`, `feedback`, `project`, `reference`).
- Add a one-line pointer to `.agents/memory/MEMORY.md`.
- Update or delete outdated memories instead of adding duplicates.
- Do not duplicate what the code, git history or `docs/` already record.

## Conventions
- Python, `src/` layout, packaged with `uv`.
- Lint/format: `ruff`. Tests: `pytest` in `tests/`, mirroring the source structure.
- CLI: `typer`. Logging: `loguru`.
- Docstrings on all modules, classes, functions and methods; type annotations on all parameters and return values.
- Conventional commits (`feat`, `fix`, `chore`, `docs`, `refactor`, `test`, ...).
- Never commit secrets.
