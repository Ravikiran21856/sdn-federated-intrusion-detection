<#
.SYNOPSIS
    AEGISNET PowerShell Backend Controller & Deployment Script.
.DESCRIPTION
    Resolves the Python environment (PyTorch + FastAPI + Uvicorn), loads .env settings,
    compiles modules, runs tests, or starts/stops/monitors the AEGISNET SDN Federated IDS backend.
.EXAMPLE
    .\START_AEGISNET.ps1
    Starts the FastAPI backend in the foreground on http://127.0.0.1:8080 and opens the dashboard.
.EXAMPLE
    .\START_AEGISNET.ps1 -Action Daemon -NoBrowser
    Starts the FastAPI backend in the background and verifies /api/health.
.EXAMPLE
    .\START_AEGISNET.ps1 -Action Test
    Byte-compiles all modules and executes the full 24-test unit & API suite.
.EXAMPLE
    .\START_AEGISNET.ps1 -Action Status
    Checks live /api/health and /api/metrics/summary of the running backend.
.EXAMPLE
    .\START_AEGISNET.ps1 -Action Stop
    Gracefully stops the background backend process tracked in output/aegisnet_server.pid.
#>

[CmdletBinding()]
param(
    [ValidateSet("Start", "Daemon", "Test", "Status", "Stop")]
    [string]$Action = "Start",

    [string]$HostAddress = "127.0.0.1",

    [ValidateRange(1, 65535)]
    [int]$Port = 8080,

    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $ProjectRoot) { $ProjectRoot = (Get-Location).Path }
Set-Location $ProjectRoot

$OutputDir = Join-Path $ProjectRoot "output"
$PidFile = Join-Path $OutputDir "aegisnet_server.pid"
$StdOutLog = Join-Path $OutputDir "server_stdout.log"
$StdErrLog = Join-Path $OutputDir "server_stderr.log"
$BaseUrl = "http://${HostAddress}:${Port}"

function Import-DotEnv {
    param([string]$EnvPath)
    if (Test-Path $EnvPath) {
        Get-Content $EnvPath | ForEach-Object {
            $line = $_.Trim()
            if ($line -and -not $line.StartsWith("#") -and $line.Contains("=")) {
                $parts = $line.Split("=", 2)
                $key = $parts[0].Trim()
                $val = $parts[1].Trim().Trim('"').Trim("'")
                if ($key -and -not [Environment]::GetEnvironmentVariable($key, "Process")) {
                    [Environment]::SetEnvironmentVariable($key, $val, "Process")
                }
            }
        }
    }
}

function Resolve-AegisPython {
    $candidates = @()
    $py314 = Join-Path $env:LOCALAPPDATA "Python\bin\python.exe"
    if (Test-Path $py314) { $candidates += $py314 }

    $pyCmd = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCmd) { $candidates += $pyCmd.Source }

    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCmd) { $candidates += $pythonCmd.Source }

    foreach ($cand in $candidates) {
        try {
            $resolved = & $cand -c "import sys, torch, fastapi, uvicorn; print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $resolved) {
                return ($resolved | Select-Object -First 1).Trim()
            }
        } catch {
            continue
        }
    }
    throw "No Python interpreter with torch, fastapi, and uvicorn installed was found. Run: pip install -r requirements.txt"
}

function Wait-ForHealth {
    param([string]$Url, [int]$TimeoutSeconds = 20)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $health = Invoke-RestMethod -Uri "$Url/api/health" -Method Get -TimeoutSec 2
            if ($health.status -eq "healthy") {
                return $health
            }
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    return $null
}

function Stop-AegisServer {
    if (Test-Path $PidFile) {
        $savedPid = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1).Trim()
        if ($savedPid -match "^\d+$") {
            $proc = Get-Process -Id ([int]$savedPid) -ErrorAction SilentlyContinue
            if ($proc) {
                Stop-Process -Id $proc.Id -Force
                Write-Host "[+] Stopped AEGISNET server (PID $savedPid)." -ForegroundColor Green
            } else {
                Write-Host "[i] Process PID $savedPid is not running." -ForegroundColor Yellow
            }
        }
        Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    } else {
        Write-Host "[i] No PID file found at $PidFile." -ForegroundColor Yellow
    }
}

Import-DotEnv -EnvPath (Join-Path $ProjectRoot ".env")
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
}

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "  AEGISNET // Federated Zero-Day SDN IDS Backend Controller (PowerShell)" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan

switch ($Action) {
    "Stop" {
        Stop-AegisServer
        break
    }

    "Status" {
        try {
            $health = Invoke-RestMethod -Uri "$BaseUrl/api/health" -Method Get -TimeoutSec 3
            $summary = Invoke-RestMethod -Uri "$BaseUrl/api/metrics/summary" -Method Get -TimeoutSec 3
            Write-Host "[OK] Backend Online at $BaseUrl" -ForegroundColor Green
            Write-Host ("     Version   : {0} | Device: {1} | DB: {2}" -f $health.version, $health.device, $health.database)
            Write-Host ("     FL Round  : {0} | Threshold (tau): {1} | WS Clients: {2}" -f $health.fl_round, $health.threshold, $health.active_ws_clients)
            Write-Host ("     Events    : {0} | Anomalies: {1} | Zero-Day: {2} | Active Rules: {3}" -f $summary.total_events, $summary.anomalies_detected, $summary.zero_day_count, $summary.active_rules_count)
        } catch {
            Write-Host "[!] AEGISNET backend is not responding at $BaseUrl" -ForegroundColor Red
            exit 1
        }
        break
    }

    "Test" {
        $pyExe = Resolve-AegisPython
        Write-Host "[*] Using Python: $pyExe" -ForegroundColor Gray
        Write-Host "[*] Byte-compiling all AEGISNET modules..." -ForegroundColor Yellow
        & $pyExe -m compileall -q -f backend data evaluation federated models sdn tests config.py run_demo.py run_simulation.py
        if ($LASTEXITCODE -ne 0) { throw "Byte-compilation failed." }

        Write-Host "[*] Running unit and API integration tests..." -ForegroundColor Yellow
        & $pyExe -m unittest discover -s tests -v
        if ($LASTEXITCODE -ne 0) { throw "Unit tests failed." }
        Write-Host "[+] All modules compiled and all tests passed!" -ForegroundColor Green
        break
    }

    "Daemon" {
        $pyExe = Resolve-AegisPython
        Stop-AegisServer | Out-Null
        Write-Host "[*] Starting AEGISNET FastAPI backend daemon via $pyExe..." -ForegroundColor Yellow
        $proc = Start-Process -FilePath $pyExe `
            -ArgumentList @("-m", "uvicorn", "backend.main:app", "--host", $HostAddress, "--port", "$Port", "--log-level", "info") `
            -WorkingDirectory $ProjectRoot `
            -RedirectStandardOutput $StdOutLog `
            -RedirectStandardError $StdErrLog `
            -PassThru `
            -WindowStyle Hidden

        Set-Content -Path $PidFile -Value $proc.Id -Encoding ASCII
        $health = Wait-ForHealth -Url $BaseUrl -TimeoutSeconds 25
        if (-not $health) {
            Stop-AegisServer
            throw "Backend failed to become healthy within 25s. Check $StdErrLog"
        }

        Write-Host "[+] Backend Running (PID $($proc.Id)) at $BaseUrl" -ForegroundColor Green
        Write-Host "    Dashboard : $BaseUrl/" -ForegroundColor White
        Write-Host "    API Docs  : $BaseUrl/docs" -ForegroundColor White
        Write-Host "    FL Round  : $($health.fl_round) | Threshold: $($health.threshold) | DB: $($health.database)" -ForegroundColor Gray
        if (-not $NoBrowser) {
            Start-Process "$BaseUrl/"
        }
        break
    }

    "Start" {
        $pyExe = Resolve-AegisPython
        Write-Host "[*] Using Python  : $pyExe" -ForegroundColor Gray
        Write-Host "[*] Dashboard URL : $BaseUrl/" -ForegroundColor Green
        Write-Host "[*] Swagger Docs  : $BaseUrl/docs" -ForegroundColor Green
        Write-Host "[*] Admin Login   : admin / admin" -ForegroundColor Cyan
        Write-Host ""
        if (-not $NoBrowser) {
            Start-Job -ScriptBlock {
                param($url)
                for ($i = 0; $i -lt 30; $i++) {
                    try {
                        $null = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 1
                        Start-Process "$url/"
                        break
                    } catch {
                        Start-Sleep -Milliseconds 500
                    }
                }
            } -ArgumentList $BaseUrl | Out-Null
        }
        & $pyExe -m uvicorn backend.main:app --host $HostAddress --port $Port --log-level info
        break
    }
}
