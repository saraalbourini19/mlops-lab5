# Rollback Guide (ml-app)

This repo is deployed with Argo CD from `deploy/` (see `argocd/application.yaml`) and uses a local minikube image (`ml-app:v1`, `imagePullPolicy: Never`) until CI bumps the tag to the GHCR image. Roll back by reverting the Git change (GitOps source of truth), then verify the Kubernetes rollout and endpoints.

## Option A — Git revert (preferred GitOps rollback)

1. Identify the bad commit and revert it (creates a new commit):
   ```powershell
   git log --oneline -5
   git revert <bad-commit-sha>
   git push origin main
   ```

2. Force Argo CD to refresh/sync (or wait for auto-sync):
   ```powershell
   argocd app get ml-app
   argocd app sync ml-app
   argocd app wait ml-app --health --operation
   ```

3. Confirm Kubernetes rolled out the reverted revision:
   ```powershell
   kubectl rollout status deployment/ml-app -n default
   kubectl get pods -l app=ml-app -n default
   kubectl describe deployment ml-app -n default | Select-String Image
   ```

## Option B — Kubernetes rollout undo (fast cluster rollback)

Use this for an immediate cluster rollback. For GitOps/Argo CD, also revert the Git commit afterward so Argo CD does not re-apply the bad revision.

```powershell
kubectl rollout history deployment/ml-app -n default
kubectl rollout undo deployment/ml-app -n default
kubectl rollout status deployment/ml-app -n default
```

To roll back to a specific revision:

```powershell
kubectl rollout undo deployment/ml-app -n default --to-revision=<revision-number>
kubectl rollout status deployment/ml-app -n default
```

## Verify service health after rollback

1. Confirm the pod is ready and service endpoints exist:
   ```powershell
   kubectl get pods -l app=ml-app -n default
   kubectl get svc ml-app -n default
   kubectl get endpoints ml-app -n default
   ```

2. Port-forward the service (minikube-friendly, local):
   ```powershell
   kubectl port-forward svc/ml-app 8000:8000 -n default
   ```

3. In another PowerShell window, verify `/health` and `/`:
   ```powershell
   curl.exe -i http://127.0.0.1:8000/health
   curl.exe -i http://127.0.0.1:8000/
   ```

   Expected:
   - `/health` returns `HTTP/1.0 200 OK` (or `HTTP/1.1 200`) with body `ok`
   - `/` returns `HTTP/1.0 200 OK` (or `HTTP/1.1 200`) with body `ml-app running`

4. (Optional) Confirm metrics endpoint is still exposed:
   ```powershell
   curl.exe -i http://127.0.0.1:8000/metrics
   ```
