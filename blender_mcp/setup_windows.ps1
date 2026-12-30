[CmdletBinding()]
param(
    [string]$PythonCommand = "py",
    [string]$PythonVersion = "3.11"
)

$ErrorActionPreference = "Stop"
$BridgeDir = (Resolve-Path $PSScriptRoot).Path
$VenvDir = Join-Path $BridgeDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$LocalConfigDir = Join-Path $env:LOCALAPPDATA "BigFish\BlenderBridge"
$ConfigPath = Join-Path $LocalConfigDir "dsh-mcp-config.json"
$SecretPath = Join-Path $LocalConfigDir "bridge-token.txt"

Write-Host "== BigFish Blender MCP setup ==" -ForegroundColor Cyan
if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating isolated Python environment..."
    if ($PythonCommand -eq "py") {
        & py "-$PythonVersion" -m venv $VenvDir
    } else {
        & $PythonCommand -m venv $VenvDir
    }
    if ($LASTEXITCODE -ne 0) { throw "Python virtual environment creation failed." }
}

Write-Host "Installing the BigFish Blender MCP server..."
& $VenvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& $VenvPython -m pip install -e $BridgeDir
if ($LASTEXITCODE -ne 0) { throw "BigFish Blender MCP installation failed." }

New-Item -ItemType Directory -Force -Path $LocalConfigDir | Out-Null
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
$token = ([System.BitConverter]::ToString($bytes)).Replace("-", "").ToLowerInvariant()

$serverPath = Join-Path $BridgeDir "server.py"
$config = @{
    mcpServers = @{
        "bigfish-blender" = @{
            command = $VenvPython
            args = @($serverPath)
            env = @{
                DSH_BLENDER_URL = "http://127.0.0.1:8765"
                DSH_BLENDER_TOKEN = $token
            }
        }
    }
}
$config | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $ConfigPath
$token | Set-Content -Encoding ASCII $SecretPath

Write-Host ""
Write-Host "Setup completed. Local files created:" -ForegroundColor Green
Write-Host "  DSH MCP config: $ConfigPath"
Write-Host "  Bridge token:   $SecretPath"
Write-Host ""
Write-Host "NEXT:"
Write-Host "1. Install/enable the dsh_blender_bridge add-on in Blender."
Write-Host "2. In Blender > Preferences > Add-ons > DSH Blender Control Bridge,"
Write-Host "   paste the token from bridge-token.txt and keep port 8765."
Write-Host "3. Click Start DSH Bridge."
Write-Host "4. Add the mcpServers entry from dsh-mcp-config.json to DSH's MCP settings."
Write-Host "5. Reload DSH MCP tools and call blender_health, then blender_inspect_scene."
Write-Host ""
Write-Host "Security: the bridge is intended for 127.0.0.1 only. Do not expose port 8765 publicly."
