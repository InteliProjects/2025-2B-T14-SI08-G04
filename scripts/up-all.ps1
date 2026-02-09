Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Ensure UTF-8 output for nicer characters
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$root = (Resolve-Path (Join-Path $PSScriptRoot ".." )).Path

Write-Host "==== Subindo TUDO (Airflow + Observability) ====" -ForegroundColor Cyan

# Services in the same compose network reach pushgateway by service name
$env:PUSHGATEWAY_URL = "http://pushgateway:9091"

Push-Location $root
try {
  & docker compose -f docker-compose-airflow.yml -f docker-compose-observability.yml up -d
} finally {
  Pop-Location
}

Write-Host "\nPronto. Acesse:" -ForegroundColor Green
Write-Host "- Prometheus:  http://localhost:9090"
Write-Host "- Grafana:     http://localhost:3000 (admin/admin)"
Write-Host "- Airflow:     http://localhost:8080"
Write-Host "- Pushgateway: http://localhost:9091"
