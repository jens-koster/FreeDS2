# Getting started

## Prerequisites
`docker`, `k3d`, `kubectl`, `helm`, `helmfile` and `uv`. Free host ports 80 and 5432.

`uv run freeds check` lists what is missing, with install commands. On Arch/Omarchy:

```sh
sudo pacman -S --needed docker kubectl helm helmfile
yay -S k3d-bin
```

## Start
```sh
uv run freeds init            # cluster + OpenBao, External Secrets, Headlamp
uv run freeds up database     # stack: postgres + pgadmin
uv run freeds ui              # web UIs (● deployed, ○ not deployed)
```

## Credentials
| What | How |
|---|---|
| Postgres superuser `postgres`, user `freeds` | `uv run freeds creds postgres` |
| pgAdmin login `admin@freeds.localhost` | `uv run freeds creds pgadmin` |
| OpenBao root token | `uv run freeds creds openbao` |
| Headlamp token | `uv run freeds token` |

Connect from the host: `psql -h localhost -U postgres -d freeds`.

## Other commands
| Command | Action |
|---|---|
| `freeds list` | Plugins and stacks |
| `freeds status` | Helm releases and OpenBao state |
| `freeds up <plugin\|stack>` | Deploy, including needed plugins |
| `freeds down <plugin\|stack>` | Remove; credentials stay in OpenBao |
| `freeds destroy` | Delete the cluster and all data |

## Tests
```sh
uv run pytest                   # unit tests
uv run pytest -m integration    # end to end; creates the cluster if missing and leaves it running
```
