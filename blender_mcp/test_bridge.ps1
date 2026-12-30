[CmdletBinding()]
param(
    [string]$BaseUrl = "http://127.0.0.1:8765",
    [string]$TokenPath = (Join-Path $env:LOCALAPPDATA "BigFish\BlenderBridge\bridge-token.txt")
)

$ErrorActionPreference = "Stop"
$BaseUrl = $BaseUrl.TrimEnd("/")
if (-not (Test-Path $TokenPath)) { throw "Bridge token file not found: $TokenPath. Run setup_windows.ps1 first." }
$token = (Get-Content -Raw -Path $TokenPath).Trim()
if ($token.Length -lt 24) { throw "Token is missing or shorter than 24 characters." }

Write-Host "Checking Blender bridge health..."
$health = Invoke-RestMethod -Uri "$BaseUrl/health" -Method Get -TimeoutSec 5
if (-not $health.ok) { throw "Bridge health check did not return ok=true." }
$health | ConvertTo-Json -Depth 5

Write-Host "Checking advertised actions..."
$tools = Invoke-RestMethod -Uri "$BaseUrl/tools" -Method Get -TimeoutSec 5
$actions = @($tools.actions)
if ($actions -notcontains "inspect_scene" -or $actions -notcontains "create_cube") { throw "Expected core actions are not advertised by the installed add-on." }
Write-Host ("Advertised actions: " + $actions.Count)

Write-Host "Checking authenticated Blender scene inspection..."
$headers = @{ Authorization = "Bearer $token"; Accept = "application/json" }
$body = @{ action = "inspect_scene"; params = @{} } | ConvertTo-Json -Depth 5
$scene = Invoke-RestMethod -Uri "$BaseUrl/execute" -Method Post -Headers $headers -ContentType "application/json" -Body $body -TimeoutSec 35
if (-not $scene.ok) { throw "Authenticated scene inspection failed." }
$scene | ConvertTo-Json -Depth 8

Write-Host "PASS: Blender bridge is responding and authenticated scene inspection succeeded." -ForegroundColor Green
Write-Host "Next verify DSH MCP registration by reloading tools and calling blender_health and blender_inspect_scene."
