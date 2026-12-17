[CmdletBinding()]
param(
    [ValidateSet('User', 'Project')]
    [string]$Scope = 'User',
    [string]$ProjectRoot = (Get-Location).Path,
    [switch]$CheckSculta
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

if ($Scope -eq 'User') {
    $dshHome = if (-not [string]::IsNullOrWhiteSpace($env:DSH_HOME)) {
        $env:DSH_HOME
    } else {
        Join-Path $HOME '.dsh'
    }
    $skillsRoot = Join-Path $dshHome 'skills'
} else {
    $skillsRoot = Join-Path (Join-Path $ProjectRoot '.dsh') 'skills'
}

$skillDir = Join-Path $skillsRoot 'bigfish-sculta-skill'
$skillFile = Join-Path $skillDir 'SKILL.md'

if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
    throw "BigFish SKILL.md not found: $skillFile"
}

$content = Get-Content -LiteralPath $skillFile -Raw
if ($content -notmatch '(?m)^name:\s*bigfish-sculta-skill\s*$') {
    throw 'Skill name metadata does not match bigfish-sculta-skill.'
}
if ($content -notmatch '(?m)^description:\s*.+$') {
    throw 'Skill description metadata is missing.'
}

Write-Host '[PASS] Skill directory exists'
Write-Host '[PASS] SKILL.md exists'
Write-Host '[PASS] Required frontmatter fields exist'
Write-Host "Skill path: $skillFile"

if ($CheckSculta) {
    $npx = Get-Command npx -ErrorAction SilentlyContinue
    if ($null -eq $npx) {
        throw 'npx was not found. Install Node.js 18+ before checking the Sculta npm/WASM backend.'
    }
    Write-Host 'Checking Sculta CLI via npx (this may download the package into the npm cache)...'
    & $npx.Source -y sculta-3d --version
    if ($LASTEXITCODE -ne 0) {
        throw "Sculta CLI check failed with exit code $LASTEXITCODE."
    }
    Write-Host '[PASS] Sculta CLI responded'
} else {
    Write-Host '[SKIP] Sculta CLI check (use -CheckSculta to run it explicitly)'
}

Write-Host ''
Write-Host 'Important: this script does not prove that DSH has loaded the Skill.'
Write-Host 'Verify the actual DSH Skill catalog and load result in a DSH session.'
