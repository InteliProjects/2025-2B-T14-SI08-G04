Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$root = (Resolve-Path (Join-Path $PSScriptRoot ".." )).Path

Write-Host "==== 1 comando: subir TUDO + rodar DataAPP ====" -ForegroundColor Cyan

# 1) Subir Airflow + Observability
# Services in the same compose network reach pushgateway by service name
$env:PUSHGATEWAY_URL = "http://pushgateway:9091"

Push-Location $root
try {
  & docker compose -f docker-compose-airflow.yml -f docker-compose-observability.yml up -d
} finally {
  Pop-Location
}

# 2) Rodar pipeline real (container dataapp-app)
# dataapp-app roda em um compose separado, então para chegar no Pushgateway (que está exposto no host)
# usamos host.docker.internal.
$env:PUSHGATEWAY_URL = "http://host.docker.internal:9091"
$env:DATAAPP_ORCHESTRATION = "docker"

Write-Host "\n==== Rodando pipeline DataAPP (Docker) ====" -ForegroundColor Cyan
Push-Location $root
try {
  & docker compose -f docker-compose.yml up --build
} finally {
  Pop-Location
}

Write-Host "\nPronto. Veja as métricas em:" -ForegroundColor Green
Write-Host "- Prometheus:  http://localhost:9090"
Write-Host "- Grafana:     http://localhost:3000 (admin/admin)"
Write-Host "- Pushgateway: http://localhost:9091"
