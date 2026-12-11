param(
    [ValidateSet('ping', 'probe')]
    [string]$Step = 'ping'
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$configPath = Join-Path $repoRoot '.env'
if (-not (Test-Path -LiteralPath $configPath)) {
    throw 'Create .env at the repository root with VLM_BASE_URL and VLM_API_KEY.'
}
foreach ($line in Get-Content -LiteralPath $configPath) {
    if ($line -match '^\s*(VLM_BASE_URL|VLM_API_KEY|VLM_TIMEOUT)\s*=(.*)$') {
        $configName = $Matches[1]
        $configValue = $Matches[2].Trim().Trim('"').Trim("'")
        [Environment]::SetEnvironmentVariable($configName, $configValue, 'Process')
    }
}
if ([string]::IsNullOrWhiteSpace($env:VLM_BASE_URL) -or
    [string]::IsNullOrWhiteSpace($env:VLM_API_KEY) -or
    $env:VLM_BASE_URL -match 'YOUR-ENDPOINT' -or
    $env:VLM_API_KEY -eq 'REPLACE_WITH_GROUP_API_KEY') {
    throw 'Fill in the real endpoint and API key in .env before running.'
}
Push-Location $repoRoot
try {
    & (Join-Path $repoRoot '.venv\Scripts\python.exe') '-X' 'utf8' 'src/run_lab.py' $Step
    $resultCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
exit $resultCode
