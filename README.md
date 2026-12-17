# ml-app — Lab 5 (Kubernetes, GitOps, Observability, Drift, Cost)

## Repository layout

| Path | Purpose |
| --- | --- |
| `app/` | `server.py` (HTTP app exposing `/health`, `/predict`, `/metrics`) and `Dockerfile` |
| `deploy/` | Deployment, Service, HPA, GatewayClass/Gateway/HTTPRoute (Argo CD source path) |
| `argocd/application.yaml` | Argo CD Application pointing at `deploy/` on `main` |
| `.github/workflows/ci.yml` | CI: builds/pushes image to GHCR and bumps the image tag in `deploy/deployment.yaml` by commit; Argo CD then syncs it |
| `monitoring/` | Prometheus `ServiceMonitor` + setup/verification instructions |
| `grafana-dashboard.json` | Four-panel dashboard: RPS, p95 latency, 5xx error rate, prediction distribution |
| `slo-alert.yaml` | PrometheusRule with recording rules + availability (99.9%) and latency (p95 ≤ 0.5s) alerts |
| `loadtest/k6-load-test.js` | k6 load test that drives CPU so the HPA scales out |
| `generate_drift_report.py` | Generates reference/shifted CSVs and the Evidently HTML drift report |
| `evidently-drift-report.html`, `drift-report.md` | Drift report artifacts |
| `COST.md` | Monthly AKS cost estimate |
| `ROLLBACK.md`, `lab5-evidence.md` | Rollback guide and cluster evidence |

## GitOps flow (CI → Argo CD)

1. A change under `app/` is pushed to `main`.
2. GitHub Actions builds `ghcr.io/<owner>/mlops-lab5:<short-sha>`, pushes it, and commits the new image tag to `deploy/deployment.yaml` (also switching `imagePullPolicy` to `IfNotPresent`).
3. Argo CD auto-syncs `deploy/` and rolls out the new image.
4. To roll back, revert the commit (or `kubectl rollout undo`) — see `ROLLBACK.md`.

> Make the GHCR package public (or add an `imagePullSecret`) so minikube can pull it. For purely local work you can still build into minikube with `minikube image build -t ml-app:v1 app` and keep `ml-app:v1` + `imagePullPolicy: Never`.

## Local build (minikube Docker driver)

```powershell
minikube start --driver=docker --cpus=4 --memory=6144 --addons=metrics-server
minikube image build -t ml-app:v1 app
kubectl apply -f deploy/
```

## Observability and load test

```powershell
kubectl apply -f monitoring/servicemonitor.yaml
kubectl apply -f slo-alert.yaml
# Grafana: import grafana-dashboard.json; see monitoring/README.md

kubectl port-forward svc/ml-app 8000:8000
k6 run loadtest/k6-load-test.js
kubectl get hpa ml-app-hpa -w
```

`/predict` includes a small CPU workload (`PREDICT_WORK_ITERATIONS`, default 40000) so the load test pushes CPU well above the HPA's 70% target and replicas scale from 1 toward 5.

## Lab 5 Verification

- **GitOps Rollback:** Argo CD synced `ml-app` and reverted bad image tags back to `v1` (commits `7538e81` bad rollout, `333b751` revert).
- **HPA Scaling:** `ml-app-hpa` (1 to 5 replicas, 70% CPU target against 100m request); see `loadtest/k6-load-test.js` and `lab5-evidence.md`.
- **Gateway API Routing:** Created `GatewayClass` `envoy` (`gateway.envoyproxy.io/gatewayclass-controller`), ran `minikube tunnel`, confirmed `ml-gateway` `PROGRAMMED: True` at `127.0.0.1` and `ml-app-route` `Accepted: True`, and verified HTTP 200 routing to `ml-app`.
