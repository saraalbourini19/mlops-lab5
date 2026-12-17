# Monthly AKS Cost Estimate (ml-app)

## Baseline Monthly Scenario (selected)
This is the single baseline used for the estimate below.

- Region: East US (Linux, Pay-As-You-Go, public pricing as of 2026-05; verify with Azure Pricing Calculator before purchase)
- AKS tier: Free tier (dev/test/lab) — control plane $0/month
- Node pool: **1 x Standard_B2s** worker node (2 vCPU, 4 GiB RAM), 24/7 (~730 hrs/month)
- OS disk: 1 x 64 GiB Standard managed disk for the node
- Workload: `ml-app` Deployment (HPA-managed, min 1 / max 5) running **1 replica at baseline** (100m CPU / 128Mi memory request; 500m / 512Mi limit)
- Networking: 1 public IP + 1 basic/standard load balancer path for Gateway/ingress, low lab egress (< 5 GB/month)
- Observability: Prometheus/Grafana installed in-cluster (no managed Azure Monitor cost in this baseline)

| Baseline component | Specification / assumption | Estimated monthly cost (USD) |
| --- | --- | ---: |
| AKS control plane | Free tier | $0.00 |
| Worker node compute | 1 x Standard_B2s, 730 hrs/month | ~$30.40 |
| OS disk | 1 x 64 GiB managed disk | ~$5.00 |
| Networking / load balancer | Public IP + LB + low egress | ~$20.00 |
| **Baseline total** | **1-node lab baseline** | **~$55.40 / month** |

## Optional Scale-Up Scenarios (not the baseline)
These are separate what-if scenarios; they do **not** change the baseline above.

| Scenario | What changes | Estimated monthly cost (USD) | Notes |
| --- | --- | ---: | --- |
| Standard AKS tier | AKS control plane moved to Standard tier | ~$73.00 + baseline compute/network = ~$128.40 | Use for uptime SLA/support needs; not required for local/lab minikube-style validation. |
| 2-node B2s pool | Add a second Standard_B2s worker node (2 nodes total) | ~$90.80 | Covers HPA scale-out when pod requests exceed single-node capacity. |
| 2 x Standard_D2s_v5 | Replace/size up to 2 x D2s_v5 nodes | ~$175.00 - $220.00 | More headroom for Prometheus/Grafana + bursty workloads; higher CPU/RAM cost. |
| HPA burst to max replicas | `ml-app` scales toward 5 replicas (100m/128Mi each) | Baseline unless nodes are added | 5 replicas fit ~500m CPU / 640Mi requests; may still require a second node depending on system pods. |
| Higher traffic/retention | More LB data processed, egress, logs/metrics retention | +$10.00 - $50.00+ | Keep Prometheus retention short and right-size requests to control cost. |

## Cost Control Notes
- HPA is configured for min 1 / max 5 replicas (`deploy/hpa.yaml`); scaling above node capacity is the trigger for node scale-out cost.
- Keep pod requests realistic (`100m/128Mi`) and limits bounded (`500m/512Mi`) to avoid over-provisioning.
- Use AKS Free tier for lab/dev; move to Standard tier only when SLA/operational requirements justify it.
