# Tech Stack

One page per component. Components that provide the same basic service are grouped in a folder: **Kubernetes**, **Kafka**, **PostgreSQL**, **Secrets**. Page names carry a short description when the product name does not say what it does (e.g. *OpenBao - Vault*). Each page states whether the component is **FreeDS infrastructure** or a **plugin**, and whether the choice is **decided** or **open**.

## FreeDS infrastructure
| Component | Purpose | Status |
|---|---|---|
| [[Docker]] | Runs the Kubernetes nodes and builds images | Decided |
| [[Kubernetes (k3s)]] | Runs and connects all services | Decided |
| [[k3d - Local Cluster]] | Creates the local k3s cluster in Docker | Decided |
| [[Traefik - Ingress]] | Web UI access on `*.localhost` | Decided |
| [[Helm - Package Manager]] | Packages and installs each component | Decided |
| [[Helmfile - Stack Deployment]] | Composes components into stacks | Decided |
| [[OpenBao - Vault]] | Secret store | Decided |
| [[External Secrets Operator - Secret Sync]] | Delivers secrets from OpenBao to services | Decided |
| [[Headlamp - Kubernetes UI]] | Cluster web UI | Decided |
| [[freeds CLI]] | Command line for cluster and stack operations | Decided |

## Plugins
| Component | Purpose | Status |
|---|---|---|
| [[S3 Object Storage]] | Shared data storage | Open: server not chosen |
| [[PostgreSQL (CloudNativePG)]] | Relational database | Decided |
| [[pgAdmin - Postgres UI]] | Web UI for PostgreSQL | Decided |
| [[Kafka (Strimzi)]] | Event streaming | Decided |
| [[Kafka UI]] | Web UI for Kafka | Open: tool not chosen |
| [[Spark]] | Distributed data processing | Open: deployment mode not chosen |
| [[Jupyter - Notebooks]] | Notebooks running against Spark | Decided |
| [[Airflow - Orchestration]] | Workflow orchestration | Decided |

## Stacks
| Stack | Plugins |
|---|---|
| `database` | [[PostgreSQL (CloudNativePG)]], [[pgAdmin - Postgres UI]] |

Start with `freeds up <stack>`; see [[freeds CLI]].

## Web UIs
All web UIs are served by [[Traefik - Ingress]] on port 80 at `http://<name>.localhost`.

| UI | URL | Component |
|---|---|---|
| Headlamp | [http://headlamp.localhost](http://headlamp.localhost) | [[Headlamp - Kubernetes UI]] (infrastructure) |
| OpenBao | [http://openbao.localhost/ui](http://openbao.localhost/ui) | [[OpenBao - Vault]] (infrastructure) |
| Traefik dashboard | [http://traefik.localhost/dashboard/](http://traefik.localhost/dashboard/) | [[Traefik - Ingress]] (infrastructure) |
| pgAdmin | [http://pgadmin.localhost](http://pgadmin.localhost) | [[pgAdmin - Postgres UI]] (plugin) |
| S3 console | [http://s3.localhost](http://s3.localhost) | [[S3 Object Storage]] (plugin) |
| Kafka UI | [http://kafka-ui.localhost](http://kafka-ui.localhost) | [[Kafka UI]] (plugin) |
| Spark UI | [http://spark.localhost](http://spark.localhost) | [[Spark]] (plugin) |
| JupyterLab | [http://jupyter.localhost](http://jupyter.localhost) | [[Jupyter - Notebooks]] (plugin) |
| Airflow | [http://airflow.localhost](http://airflow.localhost) | [[Airflow - Orchestration]] (plugin) |

## Host ports
| Port | Use |
|---|---|
| 80 | [[Traefik - Ingress]]: web UIs, S3 API (`s3-api.localhost`), OpenBao API (`openbao.localhost`) |
| 5432 | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] |
| 9092 | [[Kafka (Strimzi)\|Kafka]] external listener |
