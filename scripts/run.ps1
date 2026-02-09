Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Ensure UTF-8 output for nicer characters
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

function Write-Title([string]$text) {
  Write-Host ""
  Write-Host "==== $text ====" -ForegroundColor Cyan
}

function Require-Command([string]$name) {
  if (-not (Get-Command $name -ErrorAction SilentlyContinue)) {
    throw "Required command '$name' not found. Install it and try again."
  }
}

function Get-RepoRoot {
  $here = $PSScriptRoot
  return (Resolve-Path (Join-Path $here ".." )).Path
}

function Get-PythonExe([string]$root) {
  $venv = Join-Path $root ".venv\Scripts\python.exe"
  if (Test-Path $venv) { return $venv }
  $py = Get-Command python -ErrorAction SilentlyContinue
  if ($py) { return $py.Source }
  throw "Python not found. Create .venv or install Python and ensure it's on PATH."
}

function Invoke-Compose {
  param(
    [string]$root,
    [string[]]$files,
    [string[]]$args
  )

  $fileArgs = @()
  foreach ($f in $files) {
    $fileArgs += @("-f", (Join-Path $root $f))
  }

  Push-Location $root
  try {
    & docker compose @fileArgs @args
  } finally {
    Pop-Location
  }
}

function Show-Menu {
  Write-Host ""
  Write-Host "Escolha o que fazer (pode ser múltiplo: 1,3,5):" -ForegroundColor Yellow
  Write-Host "  1) Subir Observability (Prometheus/Grafana/Pushgateway)"
  Write-Host "  2) Subir Airflow"
  Write-Host "  3) Subir Airflow + Observability (tudo integrado)"
  Write-Host "  4) Rodar Pipeline LOCAL (python -m src.main)"
  Write-Host "  5) Rodar Pipeline DOCKER (docker compose up --build)"
  Write-Host "  6) Derrubar Observability (down)"
  Write-Host "  7) Derrubar Airflow (down)"
  Write-Host "  8) Derrubar Airflow + Observability (down)"
  Write-Host "  9) Abrir URLs (Prometheus/Grafana)"
  Write-Host "  0) Sair"
}

function Ask-YesNo([string]$prompt, [bool]$defaultNo = $true) {
  $suffix = if ($defaultNo) { "[y/N]" } else { "[Y/n]" }
  $ans = Read-Host "$prompt $suffix"
  if (-not $ans) { return -not $defaultNo }
  return $ans.Trim().ToLower() -in @("y", "yes", "s", "sim")
}

function Set-MetricsEnvForLocalPush {
  $env:PUSHGATEWAY_URL = "http://localhost:9091"
  if (-not $env:DATAAPP_ORCHESTRATION) { $env:DATAAPP_ORCHESTRATION = "cli" }
}

function Set-MetricsEnvForDockerPush {
  # From a container, localhost is the container itself.
  # host.docker.internal reaches your Windows host from Docker Desktop.
  $env:PUSHGATEWAY_URL = "http://host.docker.internal:9091"
  if (-not $env:DATAAPP_ORCHESTRATION) { $env:DATAAPP_ORCHESTRATION = "docker" }
}

function Set-MetricsEnvForComposeNetworkPush {
  # When running multiple compose files together, services reach each other by service name.
  $env:PUSHGATEWAY_URL = "http://pushgateway:9091"
}

$root = Get-RepoRoot

Write-Title "DataAPP Runner"
Require-Command "docker"

$envFile = Join-Path $root ".env"
if (-not (Test-Path $envFile)) {
  Write-Host "Aviso: .env não encontrado. Docker/Airflow/pipeline podem falhar sem variáveis." -ForegroundColor Yellow
}

Show-Menu
$selectionRaw = Read-Host "Digite sua escolha"
if (-not $selectionRaw) { exit 0 }

$selection = $selectionRaw.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }

foreach ($opt in $selection) {
  switch ($opt) {
    "1" {
      Write-Title "Subindo Observability"
      Invoke-Compose -root $root -files @("docker-compose-observability.yml") -args @("up", "-d")
    }

    "2" {
      Write-Title "Subindo Airflow"
      $enablePush = Ask-YesNo "Habilitar envio de métricas do DAG para Pushgateway?" $true
      if ($enablePush) { Set-MetricsEnvForComposeNetworkPush } else { $env:PUSHGATEWAY_URL = "" }
      Invoke-Compose -root $root -files @("docker-compose-airflow.yml") -args @("up", "-d")
    }

    "3" {
      Write-Title "Subindo Airflow + Observability (integrado)"
      $enablePush = Ask-YesNo "Habilitar envio de métricas do DAG para Pushgateway?" $false
      if ($enablePush) { Set-MetricsEnvForComposeNetworkPush } else { $env:PUSHGATEWAY_URL = "" }
      Invoke-Compose -root $root -files @("docker-compose-airflow.yml", "docker-compose-observability.yml") -args @("up", "-d")
    }

    "4" {
      Write-Title "Rodando Pipeline LOCAL"
      $enablePush = Ask-YesNo "Enviar métricas do pipeline para Pushgateway? (requer Observability rodando)" $true
      if ($enablePush) { Set-MetricsEnvForLocalPush } else { $env:PUSHGATEWAY_URL = "" }

      $pythonExe = Get-PythonExe -root $root
      Push-Location $root
      try {
        & $pythonExe -m src.main
      } finally {
        Pop-Location
      }
    }

    "5" {
      Write-Title "Rodando Pipeline DOCKER"
      $enablePush = Ask-YesNo "Enviar métricas do pipeline para Pushgateway? (requer Observability rodando)" $true
      if ($enablePush) { Set-MetricsEnvForDockerPush } else { $env:PUSHGATEWAY_URL = "" }

      Invoke-Compose -root $root -files @("docker-compose.yml") -args @("up", "--build")
    }

    "6" {
      Write-Title "Derrubando Observability"
      Invoke-Compose -root $root -files @("docker-compose-observability.yml") -args @("down")
    }

    "7" {
      Write-Title "Derrubando Airflow"
      Invoke-Compose -root $root -files @("docker-compose-airflow.yml") -args @("down")
    }

    "8" {
      Write-Title "Derrubando Airflow + Observability"
      Invoke-Compose -root $root -files @("docker-compose-airflow.yml", "docker-compose-observability.yml") -args @("down")
    }

    "9" {
      Write-Title "URLs"
      Write-Host "Prometheus: http://localhost:9090"
      Write-Host "Grafana:    http://localhost:3000 (admin/admin)"
      Write-Host "Airflow:    http://localhost:8080"
      Write-Host "Pushgateway:http://localhost:9091"
    }

    "0" { exit 0 }

    default {
      Write-Host "Opção inválida: $opt" -ForegroundColor Red
    }
  }
}

Write-Host "\nPronto." -ForegroundColor Green
