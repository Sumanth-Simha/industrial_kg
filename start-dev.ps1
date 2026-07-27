$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendRoot = Join-Path $repoRoot 'frontend'

function Get-CommandPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $command = Get-Command $Name -ErrorAction SilentlyContinue
    if (-not $command) {
        return $null
    }

    return $command.Source
}

$venvPython = Join-Path $repoRoot 'venv\Scripts\python.exe'
if (Test-Path $venvPython) {
    $pythonPath = $venvPython
} else {
    $pythonPath = Get-CommandPath -Name 'python'
    if (-not $pythonPath) {
        $pythonPath = Get-CommandPath -Name 'py'
    }
}

if (-not $pythonPath) {
    throw 'Python was not found on PATH. Install Python or activate the repository environment before running start-dev.'
}

$npmPath = Get-CommandPath -Name 'npm.cmd'
if (-not $npmPath) {
    throw 'npm was not found on PATH. Install Node.js before running start-dev.'
}

Write-Host 'Starting backend on http://127.0.0.1:8000' -ForegroundColor Cyan
Start-Process -FilePath $pythonPath -ArgumentList @('-m', 'uvicorn', 'app:app', '--reload', '--host', '127.0.0.1', '--port', '8000') -WorkingDirectory $repoRoot

Write-Host 'Starting frontend on http://127.0.0.1:5173' -ForegroundColor Cyan
Start-Process -FilePath $npmPath -ArgumentList @('run', 'dev', '--', '--host', '127.0.0.1', '--port', '5173') -WorkingDirectory $frontendRoot

Write-Host 'Both servers are launching in separate windows.' -ForegroundColor Green
