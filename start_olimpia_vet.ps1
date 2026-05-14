$ErrorActionPreference = "SilentlyContinue"

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$url = "http://127.0.0.1:5000/doencas/"

function Test-App {
    try {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 2
        return $response.StatusCode -eq 200
    } catch {
        return $false
    }
}

if (-not (Test-App)) {
    $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source
    if (-not $python) {
        $python = (Get-Command python3.exe -ErrorAction SilentlyContinue).Source
    }

    if ($python) {
        Start-Process -FilePath $python -ArgumentList "run.py" -WorkingDirectory $projectDir -WindowStyle Minimized
        for ($i = 0; $i -lt 20; $i++) {
            Start-Sleep -Milliseconds 500
            if (Test-App) {
                break
            }
        }
    }
}

Start-Process $url
