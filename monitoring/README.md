# Monitoring setup (Prometheus + Grafana + SLO alert)

These manifests assume the `kube-prometheus-stack` Helm chart installed with
release name `prometheus` in the `monitoring` namespace, which is why the
`PrometheusRule` and `ServiceMonitor` carry the label `release: prometheus`.

## Install

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
kubectl create namespace monitoring
helm install prometheus prometheus-community/kube-prometheus-stack `
  --namespace monitoring `
  --set grafana.adminPassword=admin
```

## Wire up ml-app metrics and the SLO alert

```powershell
kubectl apply -f monitoring/servicemonitor.yaml
kubectl apply -f slo-alert.yaml
```

Verify Prometheus is scraping the `ml-app` target (`job="ml-app"`):

```powershell
kubectl get servicemonitor ml-app -n default
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090
# Open http://127.0.0.1:9090/targets and look for job="ml-app" (UP)
# Check the SLO rule loaded: http://127.0.0.1:9090/rules
```

## Grafana dashboard

```powershell
kubectl port-forward -n monitoring svc/prometheus-grafana 3000:80
# Open http://127.0.0.1:3000 (admin / admin)
# Dashboards -> Import -> upload grafana-dashboard.json -> select Prometheus datasource
```

## Check the alert fired

```powershell
# Generate 5xx responses? ml-app only returns 5xx on internal errors, so the
# latency alert is easiest to trigger with the k6 load test:
k6 run loadtest/k6-load-test.js
# Then inspect firing alerts:
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-alertmanager 9093:9093
# Open http://127.0.0.1:9093
```

## Notes

- The dashboard and `slo-alert.yaml` query `job="ml-app"`. The ServiceMonitor
  sets `jobLabel: app` on the `ml-app` Service so the Prometheus `job` label is
  exactly `ml-app`.
- The ServiceMonitor uses port name `http`, which matches `deploy/service.yaml`.
