[CmdletBinding()]
param(
    [string]$Workspace = (Join-Path $HOME 'BigFish-Workspace'),
    [switch]$SkipBuild
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$runtimeDir = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\runtime'))
$packageFile = Join-Path $runtimeDir 'package.json'
if (-not (Test-Path -LiteralPath $packageFile -PathType Leaf)) {
    throw "BigFish runtime package not found: $packageFile"
}

$node = Get-Command node.exe -ErrorAction SilentlyContinue
if ($null -eq $node) { $node = Get-Command node -ErrorAction SilentlyContinue }
if ($null -eq $node) { throw 'Node.js 18+ is required. Install Node.js, reopen PowerShell, and retry.' }

$nodeVersion = (& $node.Source --version).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Unable to read Node.js version.' }
if ($nodeVersion -notmatch '^v(\d+)\.') { throw "Unrecognized Node.js version: $nodeVersion" }
if ([int]$Matches[1] -lt 18) { throw "Node.js 18+ is required. Found $nodeVersion" }

New-Item -ItemType Directory -Path $Workspace -Force | Out-Null
$env:BIGFISH_WORKSPACE = [System.IO.Path]::GetFullPath($Workspace)

Push-Location $runtimeDir
try {
    Write-Host "Installing BigFish Runtime dependencies in: $runtimeDir"
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if ($null -eq $npm) { $npm = Get-Command npm -ErrorAction SilentlyContinue }
    if ($null -eq $npm) { throw 'npm was not found. Reinstall Node.js with npm included.' }

    & $npm.Source install
    if ($LASTEXITCODE -ne 0) { throw "npm install failed with exit code $LASTEXITCODE." }

    if (-not $SkipBuild) {
        & $npm.Source run build
        if ($LASTEXITCODE -ne 0) { throw "BigFish Runtime build failed with exit code $LASTEXITCODE." }
    }

    $entry = Join-Path $runtimeDir 'dist\index.js'
    if (-not $SkipBuild -and -not (Test-Path -LiteralPath $entry -PathType Leaf)) {
        throw 'Build did not produce runtime\dist\index.js.'
    }

    Write-Host ''
    Write-Host '[PASS] BigFish Runtime dependencies installed.' -ForegroundColor Green
    if (-not $SkipBuild) { Write-Host '[PASS] TypeScript runtime build completed.' -ForegroundColor Green }
    Write-Host "Workspace: $env:BIGFISH_WORKSPACE"
    Write-Host ''
    Write-Host 'Add this entry to the DSH MCP configuration, merging it with existing servers:'
    Write-Host '{'
    Write-Host '  "mcpServers": {'
    Write-Host '    "bigfish": {'
    Write-Host '      "command": "node",'
    Write-Host ('      "args": ["' + $entry + '"],')
    Write-Host ('      "env": { "BIGFISH_WORKSPACE": "' + $env:BIGFISH_WORKSPACE + '" }')
    Write-Host '    }'
    Write-Host '  }'
    Write-Host '}'
    Write-Host ''
    Write-Host 'Sculta MCP is a separate server. See runtime\README.md for its configuration.'
    Write-Host 'AI 3D and AI PBR model weights are NOT downloaded by this installer.'
} finally {
    Pop-Location
}
