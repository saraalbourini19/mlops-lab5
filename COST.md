# Monthly AKS Cost Estimate (ml-app)

## Assumptions
- Region: East US (baseline Linux pricing)
- Cluster: 1 system pool node + 1 user worker node (Standard_B2s or Standard_D2s_v5 equivalent)
- Workload: `ml-app` running 2 replicas by default (HPA scaling up under load), 100m CPU / 128Mi memory requests per pod (500m / 512Mi limits)
- Observability & routing: Prometheus/Grafana monitoring and Gateway API / load balancer ingress

## Estimated Monthly Cost Breakdown
| Component | Specification / Notes | Estimated Monthly Cost (USD) |
| --- | --- | --- |
| AKS Control Plane | Standard tier (or Free tier for dev/test) | $0 - $73 |
| Worker Nodes (Compute) | 1-2 general-purpose Linux VMs running 24/7 | $60 - $140 |
| OS Disks & Storage | Managed OS disks for nodes | $10 - $25 |
| Networking & Load Balancing | Public IP / Load Balancer / egress traffic | $10 - $30 |
| **Total Estimated Cost** | **Approximate monthly baseline** | **$80 - $268 / month** |

## Scaling & Cost Notes
- HPA scaling above 2 replicas increases CPU and memory pressure and can trigger extra worker nodes if requests exceed node capacity.
- Keeping Prometheus retention short and right-sizing pod requests avoids over-provisioning.
