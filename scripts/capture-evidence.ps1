# Captures Lab 5 cluster evidence into evidence/cluster-state.txt
# Usage: powershell -ExecutionPolicy Bypass -File scripts/capture-evidence.ps1

$ErrorActionPreference = "Continue"
$outDir = Join-Path (Get-Location) "evidence"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$outFile = Join-Path $outDir "cluster-state.txt"

function Section($title, $cmd) {
    "`n===== $title =====" | Tee-Object -FilePath $outFile -Append
    try { Invoke-Expression $cmd 2>&1 | Tee-Object -FilePath $outFile -Append }
    catch { "ERROR: $_" | Tee-Object -FilePath $outFile -Append }
}

"" | Set-Content -Path $outFile

Section "Date" 'Get-Date -Format "yyyy-MM-dd HH:mm:ss K"'
Section "Deployment, Pods, Service" 'kubectl get deploy,po,svc -l app=ml-app -n default -o wide'
Section "Deployment image" 'kubectl get deploy ml-app -n default -o jsonpath="{.spec.template.spec.containers[0].image}`n"'
Section "HPA" 'kubectl get hpa ml-app-hpa -n default'
Section "Gateway API" 'kubectl get gatewayclass,gateway,httproute -n default'
Section "ServiceMonitor / PrometheusRule" 'kubectl get servicemonitor ml-app -n default; kubectl get prometheusrule ml-app-slo-alerts -n default'
Section "Recent git commits" 'git log --oneline -8'
Section "Argo CD app" 'argocd app get ml-app'

Write-Host "`nSaved to $outFile"
