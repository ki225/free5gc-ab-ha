# free5GC Active/Backup High Availability — Final Project

**CNDI Group 02** · [Slides](https://docs.google.com/presentation/d/1lmkqsWDwa1qmwQOj45zuBuyWrMlR0-vzWiTCtxwUvRM/edit?usp=sharing)

**Team members**　吳宥德、黃詠綺、魏伯儒、陳玨嶧

We deployed free5GC on a single Kubernetes node and implemented active/backup failover for the AMF, SMF and UPF. Our goal is to preserve existing PDU sessions so UEs can continue exchanging data and completing signaling procedures after a failure.

## Active/Backup design

```mermaid
---
config:
  flowchart:
    nodeSpacing: 16
    rankSpacing: 24
    padding: 8
    wrappingWidth: 290
    subGraphTitleMargin:
      bottom: 10
---
flowchart TB
    subgraph VM["Ubuntu VM"]
        subgraph K8s["Single-node Kubernetes cluster"]
            subgraph Relay["N2 relay"]
                RA[Active Pod] <--> RB[Backup Pod]
            end
            subgraph UPF["UPF"]
                UA[Active Pod] <--> UB[Backup Pod]
            end
            subgraph CP["Control plane"]
                subgraph AMF["AMF Pod"]
                    direction TB
                    AA[Active]
                    AB[Backup]
                end
                subgraph SMF["SMF Pod"]
                    direction TB
                    SA[Active]
                    SB[Backup]
                end
                AMF <--> State["Node-local hostPath"]
                SMF <--> State
            end
            subgraph DB["MongoDB replica set"]
                DB1[DB Pod 1] <--> DB2[DB Pod 2] <--> DB3[DB Pod 3]
            end
            Relay & UPF & CP & DB ~~~ Other["Other NFs · gNB · UE · WebUI"]
        end
    end
    classDef active fill:#304ec9,stroke:#304ec9,color:#fff
    classDef backup fill:#edf2ff,stroke:#304ec9,color:#243fa6
    classDef mongo fill:#e3f7f2,stroke:#087f73,color:#00675d
    classDef shared fill:#e4edf6,stroke:#8aa5bf,color:#19354e
    class RA,UA,AA,SA active
    class RB,UB,AB,SB backup
    class DB1,DB2,DB3 mongo
    class State,Other shared
    style VM fill:#eef2ff,stroke:#546cc4,color:#15264b
    style K8s fill:#f7faff,stroke:#90a9c4,color:#19354e
    style Relay fill:#fff,stroke:#c3d0e9,color:#15264b
    style UPF fill:#fff,stroke:#c3d0e9,color:#15264b
    style CP fill:#fff,stroke:#c3d0e9,color:#15264b
    style DB fill:#fff,stroke:#c3d0e9,color:#15264b
    style AMF fill:#f5f8ff,stroke:#879bc8,color:#15264b
    style SMF fill:#f5f8ff,stroke:#879bc8,color:#15264b
```

| Component | Failover level | Active ownership | State recovery |
| --- | --- | --- | --- |
| [AMF](NFs/amf/internal/context/ha_store.go) | **Container** (same Pod) | An exclusive `flock` on the AMF’s `owner.lock` allows one container to serve UEs. | The standby restores UE contexts and NAS counters from a validated checkpoint. A replacement Pod can read the same checkpoint from the node’s `hostPath`. |
| [SMF](NFs/smf/internal/context/ha_store.go) | **Container** (same Pod) | The SMF acquires its own `owner.lock` with `flock` before registering with the NRF or opening sockets. | The standby or replacement Pod restores [PDU sessions and PFCP state](NFs/smf/internal/context/ha_checkpoint.go) from a checkpoint on `hostPath`. An unresolved transaction blocks takeover. |
| [N2 relay](NFs/amf/internal/n2relay/handoff_linux.go) | **Pod** (`hostNetwork`) | Only the holder of [`relay-owner.lock`](NFs/amf/internal/n2relay/retained_linux.go) forwards traffic. | The active relay passes both SCTP socket descriptors to the standby over a Unix socket. On takeover, the standby resumes forwarding on those sockets. |
| [UPF](ha/k8s/upf-owner.sh) | **Pod** ([split Pods](ha/k8s/split_slots.py)) | Only the Pod holding the exclusive `flock` on `/ha-upf/owner.lock` can start the UPF. | The standby claims the service IP and MAC. The SMF then reinstalls forwarding rules over PFCP. |
| [MongoDB](ha/lab/db_replica.py) | **Replica set** (three Pods) | Two of three votes elect a primary. | The secondaries replicate the primary’s data. If the primary fails, the surviving pair elects a new primary and resumes majority writes. |

---

## Original free5GC project documentation

## What is free5GC

The free5GC (a Linux Foundation project) is an open-source project for 5th generation (5G) mobile core networks. The ultimate goal of this project is to implement the 5G core network (5GC) defined in 3GPP Release 15 (R15) and beyond.

For more information, please refer to [free5GC official site](https://free5gc.org/).

## Documentation

For document, please refer to [free5gc.org/guide/](https://free5gc.org/guide/).

## Discussion

For questions and support please use the [official forum](https://forum.free5gc.org). The issue list of this repo is exclusively for bug reports and feature requests.

## Contributing

We welcome you for contribution via [GitHub Pull Request](https://github.com/free5gc/free5gc/pulls).

## Release Note

Detailed changes for each release are documented in the [release notes](https://github.com/free5gc/free5gc/releases).

## License

free5GC is now under [Apache 2.0](https://github.com/free5gc/free5gc/blob/master/LICENSE.txt) license.

