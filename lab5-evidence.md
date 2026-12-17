## Deployment, Pods, and Service
NAME                         READY   STATUS    RESTARTS   AGE
pod/ml-app-c4587676b-s24f9   1/1     Running   0          24h

NAME             TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)    AGE
service/ml-app   ClusterIP   10.101.5.1   <none>        8000/TCP   25h
## HPA
NAME         REFERENCE           TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
ml-app-hpa   Deployment/ml-app   cpu: 1%/70%   1         5         1          25h
## Gateway API Resources
NAME                                           CONTROLLER                                      ACCEPTED   AGE
gatewayclass.gateway.networking.k8s.io/envoy   gateway.envoyproxy.io/gatewayclass-controller   True       15m

NAME                                           CLASS   ADDRESS     PROGRAMMED   AGE
gateway.gateway.networking.k8s.io/ml-gateway   envoy   127.0.0.1   True        25h

NAME                                               HOSTNAMES   AGE
httproute.gateway.networking.k8s.io/ml-app-route               25h

---

## Additional evidence to capture before recording

Run `powershell -ExecutionPolicy Bypass -File scripts/capture-evidence.ps1`
(or run the commands manually) and paste/screenshot the results during the video.

### 1. Argo CD sync (Checkpoint 2)
```powershell
argocd app get ml-app
argocd app sync ml-app
argocd app wait ml-app --health --operation
```
Expected: `Sync Status: Synced`, `Health Status: Healthy`, and the deployment image
matching the latest CI commit `chore(ci): deploy <short-sha>`.

### 2. CI → Argo CD flow (Checkpoint 2)
- Push a change under `app/` to `main`.
- GitHub Actions run: build/push `ghcr.io/<owner>/mlops-lab5:<short-sha>` then commit
  `chore(ci): deploy <short-sha>` touching `deploy/deployment.yaml`.
- Argo CD detects the commit and rolls out the new image.

### 3. Bad rollout and rollback (Checkpoint 2)
Bad rollout commit: `7538e81` (`image: ml-app:v999`), rollback commit: `333b751`
(`git revert`). Verify with:
```powershell
git log --oneline -5
kubectl rollout status deployment/ml-app -n default
kubectl describe deployment ml-app -n default | Select-String Image
```

### 4. Prometheus target + SLO rules (Checkpoint 4)
```powershell
kubectl apply -f monitoring/servicemonitor.yaml
kubectl apply -f slo-alert.yaml
kubectl get servicemonitor ml-app -n default
kubectl get prometheusrule ml-app-slo-alerts -n default
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090
# http://127.0.0.1:9090/targets  -> job="ml-app" UP
# http://127.0.0.1:9090/rules    -> ml-app-slo-alerts loaded
```

### 5. Load test and HPA scaling (Checkpoint 3)
```powershell
kubectl port-forward svc/ml-app 8000:8000
k6 run loadtest/k6-load-test.js
kubectl get hpa ml-app-hpa -w
kubectl get pods -l app=ml-app -w
```
Expected: CPU utilization rises well above 70% and `REPLICAS` increases from 1
toward 5, then returns to 1 after the load test ends.

### 6. Dashboard and alert firing (Checkpoint 4)
- Import `grafana-dashboard.json` in Grafana (`monitoring/README.md`).
- During the k6 load test show all four panels populated: RPS, p95 latency,
  5xx error rate, prediction distribution.
- Show the firing alert in Alertmanager (`http://127.0.0.1:9093`) or Prometheus
  `/alerts` (e.g. `MlAppLatencySLOBreached`).
