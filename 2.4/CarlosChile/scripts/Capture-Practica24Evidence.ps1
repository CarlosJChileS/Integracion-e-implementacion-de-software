param(
    [string] $BaseUrl = 'http://127.0.0.1:8000'
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$credentialPath = Join-Path $projectRoot 'storage/app/private/practica24-demo.local.json'
$evidenceDirectory = Join-Path $PSScriptRoot '../evidencias'

if (-not (Test-Path -LiteralPath $credentialPath)) {
    throw 'Primero ejecuta php artisan practica24:prepare-demo; el archivo local de tokens no se incluye en la entrega.'
}

$credentials = Get-Content -LiteralPath $credentialPath -Raw | ConvertFrom-Json
$client = [System.Net.Http.HttpClient]::new()
$client.DefaultRequestHeaders.Accept.ParseAdd('application/json')
New-Item -ItemType Directory -Force -Path $evidenceDirectory | Out-Null

function Invoke-Practica24Request([string] $Name, [string] $Path, [string] $Token) {
    $request = [System.Net.Http.HttpRequestMessage]::new([System.Net.Http.HttpMethod]::Get, "$BaseUrl$Path")
    if ($Token) {
        $request.Headers.Authorization = [System.Net.Http.Headers.AuthenticationHeaderValue]::new('Bearer', $Token)
    }
    $response = $client.SendAsync($request).GetAwaiter().GetResult()
    $body = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
    $result = [ordered]@{
        case = $Name
        method = 'GET'
        path = $Path
        http_status = [int] $response.StatusCode
        response = if ($body) { ConvertFrom-Json $body -AsHashtable } else { $null }
        authorization_header = if ($Token) { '[REDACTED]' } else { $null }
        observed_at = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK')
    }
    $result | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $evidenceDirectory "local-http-$Name.json") -Encoding utf8
    return $result
}

$results = @(
    (Invoke-Practica24Request 'P1' '/api/resumen-solicitud/101' $credentials.authorized_token),
    (Invoke-Practica24Request 'P2' '/api/resumen-solicitud/101' ''),
    (Invoke-Practica24Request 'P3' '/api/resumen-solicitud/101' $credentials.unauthorized_token),
    (Invoke-Practica24Request 'P4' '/api/enrollments' '')
)

$expected = @{ P1 = 200; P2 = 401; P3 = 403; P4 = 401 }
$failures = @($results | Where-Object { $_.http_status -ne $expected[$_.case] })
if ($failures.Count -gt 0) {
    throw "Resultado HTTP inesperado en: $($failures.case -join ', '). Revisa el servidor local."
}

$gitIgnore = git -C $projectRoot check-ignore '.env' 'storage/app/private/practica24-demo.local.json'
$trackedEnv = git -C $projectRoot ls-files --error-unmatch '.env' 2>$null
$security = [ordered]@{
    env_ignored = $gitIgnore -contains '.env'
    local_demo_tokens_ignored = $gitIgnore -contains 'storage/app/private/practica24-demo.local.json'
    env_tracked = [bool] $trackedEnv
    expected_http_statuses = $expected
    checked_at = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK')
}
$security | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $evidenceDirectory 'local-security-check.json') -Encoding utf8

if (-not $security.env_ignored -or $security.env_tracked -or -not $security.local_demo_tokens_ignored) {
    throw 'La comprobación local de exclusión de secretos no pasó.'
}

$results | Select-Object case,http_status,path,authorization_header,observed_at | Format-Table -AutoSize
Write-Output "Evidencias redacted guardadas en $evidenceDirectory"
