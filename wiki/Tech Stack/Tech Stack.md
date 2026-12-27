# Tech Stack

One page per component. Each page states whether the component is **FreeDS infrastructure** or a **plugin**, and whether the choice is **decided** or **open**.

## FreeDS infrastructure
| Component | Purpose | Status |
|---|---|---|
| [[Docker]] | Runs the Kubernetes nodes and builds images | Decided |
| [[Kubernetes (k3s)]] | Runs and connects all services | Decided |
| [[k3d]] | Creates the local k3s cluster in Docker | Decided |
| [[Traefik]] | Web UI access on `*.localhost` | Decided |
| [[Helm]] | Packages and installs each component | Decided |
| [[Helmfile]] | Composes components into stacks | Decided |
| [[OpenBao]] | Secret store | Decided |
| [[External Secrets Operator]] | Delivers secrets from OpenBao to services | Decided |
| [[Headlamp]] | Cluster web UI | Decided |
| [[freeds CLI]] | Command line for cluster and stack operations | Decided |

## Plugins
| Component | Purpose | Status |
|---|---|---|
| [[S3 Object Storage]] | Shared data storage | Open: server not chosen |
| [[PostgreSQL (CloudNativePG)]] | Relational database | Decided |
| [[Kafka (Strimzi)]] | Event streaming | Decided |
| [[Kafka UI]] | Web UI for Kafka | Open: tool not chosen |
| [[Spark]] | Distributed data processing | Open: deployment mode not chosen |
| [[Jupyter]] | Notebooks running against Spark | Decided |
| [[Airflow]] | Workflow orchestration | Decided |

## Web UIs
All web UIs are served by [[Traefik]] on port 80 at `http://<name>.localhost`.

| UI | URL | Component |
|---|---|---|
| Headlamp | [http://headlamp.localhost](http://headlamp.localhost) | [[Headlamp]] (infrastructure) |
| OpenBao | [http://openbao.localhost/ui](http://openbao.localhost/ui) | [[OpenBao]] (infrastructure) |
| Traefik dashboard | [http://traefik.localhost](http://traefik.localhost) | [[Traefik]] (infrastructure) |
| S3 console | [http://s3.localhost](http://s3.localhost) | [[S3 Object Storage]] (plugin) |
| Kafka UI | [http://kafka-ui.localhost](http://kafka-ui.localhost) | [[Kafka UI]] (plugin) |
| Spark UI | [http://spark.localhost](http://spark.localhost) | [[Spark]] (plugin) |
| JupyterLab | [http://jupyter.localhost](http://jupyter.localhost) | [[Jupyter]] (plugin) |
| Airflow | [http://airflow.localhost](http://airflow.localhost) | [[Airflow]] (plugin) |

## Host ports
| Port | Use |
|---|---|
| 80 | [[Traefik]]: web UIs, S3 API (`s3-api.localhost`), OpenBao API (`openbao.localhost`) |
| 5432 | [[PostgreSQL (CloudNativePG)\|PostgreSQL]] |
| 9092 | [[Kafka (Strimzi)\|Kafka]] external listener |
