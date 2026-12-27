---
type: plugin
status: open
tags: [techstack, plugin, open]
---
# Kafka UI

> **Plugin** · Open: tool not chosen

## What it is
A web UI for browsing Kafka topics, messages and consumer groups.

## Role in FreeDS
Gives a view into [[Kafka (Strimzi)|Kafka]], reachable through [[Traefik - Ingress]].

## Rationale
Pending decision.

## Candidates
| Tool | Notes |
|---|---|
| AKHQ | Used in FreeDS1. |
| Kafdrop | Used in FreeDS1. |

## Web UIs
- Kafka UI: [http://kafka-ui.localhost](http://kafka-ui.localhost)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `kafka` |
| Container port | AKHQ: 8080 · Kafdrop: 9000 |
| Host access | [http://kafka-ui.localhost](http://kafka-ui.localhost) via [[Traefik - Ingress]] |
| Connects to | [[Kafka (Strimzi)\|Kafka]] bootstrap service |

## Links
- https://akhq.io
- https://github.com/obsidiandogs/kafdrop
- [[Tech Stack]]
