
## Lab 5 Verification
- **GitOps Rollback:** Argo CD synced `ml-app` and reverted bad image tags back to `v1`.
- **HPA Scaling:** `ml-app-hpa` (1 to 5 replicas, 70% CPU target against 100m request) tracked CPU from 32m up to 71m under `/health` load (`BaseHTTP/0.6`).
- **Gateway API Routing:** Created `GatewayClass` `envoy` (`gateway.envoyproxy.io/gatewayclass-controller`), ran `minikube tunnel`, confirmed `ml-gateway` `PROGRAMMED: True` at `127.0.0.1` and `ml-app-route` `Accepted: True`, and verified HTTP 200 routing to `ml-app`.
