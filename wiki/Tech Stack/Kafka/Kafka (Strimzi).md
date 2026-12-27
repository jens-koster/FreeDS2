---
type: plugin
status: decided
tags: [techstack, plugin]
---
# Kafka (Strimzi)

> **Plugin** · Decided

## What it is
Apache Kafka is a distributed event streaming platform. Strimzi is a Kubernetes operator that runs Kafka clusters.

## Role in FreeDS
- Event streaming for real-time labs.
- Runs in KRaft mode (no ZooKeeper), as in FreeDS1.
- Topics and users are declared in configuration; the operator creates them.
- Web UI: see [[Kafka UI]].

## Rationale
- **Kafka:** carried over from FreeDS1; the standard for event streaming.
- **Strimzi:** declarative topics and users; handles listener configuration, including access from the host. Maintained CNCF project; avoids Bitnami charts.

## Web UIs
- [[Kafka UI]]: [http://kafka-ui.localhost](http://kafka-ui.localhost) (separate plugin)

## Configuration
Planned values; verified when the component is implemented.

| Setting | Value |
|---|---|
| Namespace | `kafka` |
| Mode | KRaft |
| In cluster | `<cluster>-kafka-bootstrap.kafka.svc.cluster.local:9092` |
| Host access | `localhost:9092` (external listener) |
| Credentials | Kafka users in [[OpenBao - Vault]] at `freeds/<plugin>/` |
| Storage | Persistent volumes |

## Links
- https://kafka.apache.org
- https://strimzi.io
- [[Tech Stack]]
