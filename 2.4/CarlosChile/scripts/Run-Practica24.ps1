$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$sqlitePath = Join-Path $projectRoot 'database/database.sqlite'
$server = $null
$users = $null
$states = $null

try {
    foreach ($port in @(8000, 8091, 8092)) {
        if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
            throw "El puerto $port ya está ocupado. Detén el servicio existente y vuelve a ejecutar."
        }
    }
    if (-not (Test-Path -LiteralPath $sqlitePath)) {
        New-Item -ItemType File -Path $sqlitePath | Out-Null
    }
    Push-Location $projectRoot
    php artisan migrate --force
    php artisan db:seed --force
    php artisan practica24:prepare-demo

    $users = Start-Process -FilePath 'php' -ArgumentList @('-S', '127.0.0.1:8091', '3.3/servicios/usuarios/router.php') -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
    $states = Start-Process -FilePath 'php' -ArgumentList @('-S', '127.0.0.1:8092', '3.3/servicios/estados/router.php') -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
    $server = Start-Process -FilePath 'php' -ArgumentList @('artisan', 'serve', '--host=127.0.0.1', '--port=8000') -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru

    $deadline = [DateTime]::UtcNow.AddSeconds(20)
    $ready = $false
    while ([DateTime]::UtcNow -lt $deadline) {
        try {
            $null = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/up' -TimeoutSec 1
            $ready = $true
            break
        } catch {
            Start-Sleep -Milliseconds 300
        }
    }
    if (-not $ready) { throw 'Laravel no inició en 127.0.0.1:8000 dentro del tiempo esperado.' }

    & (Join-Path $PSScriptRoot 'Capture-Practica24Evidence.ps1') -BaseUrl 'http://127.0.0.1:8000'
}
finally {
    foreach ($process in @($server, $users, $states)) {
        if ($process -and -not $process.HasExited) {
            Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
        }
    }
    foreach ($port in @(8000, 8091, 8092)) {
        Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
            Select-Object -ExpandProperty OwningProcess -Unique |
            ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
    }
    if ((Get-Location).Path -eq $projectRoot) { Pop-Location }
}
