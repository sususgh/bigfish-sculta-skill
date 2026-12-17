[CmdletBinding()]
param(
    [ValidateSet('User', 'Project')]
    [string]$Scope = 'User',
    [string]$ProjectRoot = (Get-Location).Path,
    [string]$Version = 'main',
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repo = 'sususgh/bigfish-sculta-skill'
$archiveUrl = if ($Version -eq 'main') {
    "https://github.com/$repo/archive/refs/heads/main.zip"
} else {
    "https://github.com/$repo/archive/refs/tags/$Version.zip"
}

if ($Scope -eq 'User') {
    $dshHome = if (-not [string]::IsNullOrWhiteSpace($env:DSH_HOME)) {
        $env:DSH_HOME
    } else {
        Join-Path $HOME '.dsh'
    }
    $skillsRoot = Join-Path $dshHome 'skills'
} else {
    if (-not (Test-Path -LiteralPath $ProjectRoot -PathType Container)) {
        throw "ProjectRoot does not exist: $ProjectRoot"
    }
    $skillsRoot = Join-Path (Join-Path $ProjectRoot '.dsh') 'skills'
}

$destination = Join-Path $skillsRoot 'bigfish-sculta-skill'
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("bigfish-install-" + [guid]::NewGuid().ToString('N'))
$zipPath = Join-Path $tempRoot 'bigfish.zip'
$extractRoot = Join-Path $tempRoot 'extract'

try {
    New-Item -ItemType Directory -Path $tempRoot -Force | Out-Null
    Invoke-WebRequest -Uri $archiveUrl -OutFile $zipPath -UseBasicParsing
    Expand-Archive -LiteralPath $zipPath -DestinationPath $extractRoot -Force

    $sourceDir = Get-ChildItem -LiteralPath $extractRoot -Directory | Select-Object -First 1
    if ($null -eq $sourceDir) {
        throw 'The downloaded archive did not contain a repository folder.'
    }

    $sourceSkill = Join-Path $sourceDir.FullName 'SKILL.md'
    if (-not (Test-Path -LiteralPath $sourceSkill -PathType Leaf)) {
        throw 'SKILL.md was not found at the repository root. Installation aborted.'
    }

    $skillText = Get-Content -LiteralPath $sourceSkill -Raw
    if ($skillText -notmatch '(?m)^name:\s*bigfish-sculta-skill\s*$' -or
        $skillText -notmatch '(?m)^description:\s*.+$') {
        throw 'SKILL.md frontmatter is missing the required BigFish name or description.'
    }

    New-Item -ItemType Directory -Path $skillsRoot -Force | Out-Null
    if (Test-Path -LiteralPath $destination) {
        if (-not $Force) {
            throw "BigFish already exists at '$destination'. Re-run with -Force to replace it."
        }
        $backup = "$destination.backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
        Move-Item -LiteralPath $destination -Destination $backup
        Write-Host "Existing installation backed up to: $backup"
    }

    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    Copy-Item -Path (Join-Path $sourceDir.FullName '*') -Destination $destination -Recurse -Force

    if (-not (Test-Path -LiteralPath (Join-Path $destination 'SKILL.md') -PathType Leaf)) {
        throw 'Post-install verification failed: SKILL.md is missing.'
    }

    Write-Host ''
    Write-Host 'BigFish Skill files installed successfully.' -ForegroundColor Green
    Write-Host "Scope:       $Scope"
    Write-Host "Version:     $Version"
    Write-Host "Destination: $destination"
    Write-Host ''
    Write-Host 'Next: open DSH, refresh/start a session, and verify bigfish-sculta-skill appears in the Skill catalog.'
    Write-Host 'This script installs the Skill files only. It does not install Sculta, Blender, AI model weights, or game engines.'
} finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force
    }
}
